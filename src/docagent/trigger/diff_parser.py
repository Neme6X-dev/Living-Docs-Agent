"""Analyse d'un diff Git pour identifier les lignes modifiées."""

import re
import subprocess
from typing import Optional


def get_file_at_ref(repo_path: str, ref: str, filepath: str) -> bytes:
    """Retourne le contenu d'un fichier à un ref Git donné.

    Exécute ``git show <ref>:<filepath>`` en sous-processus.
    Soulève CalledProcessError si le fichier n'existe pas à ce ref.

    Args:
        repo_path: Chemin absolu ou relatif vers le dépôt Git.
        ref: Référence Git (commit, branche, HEAD~1, etc.).
        filepath: Chemin relatif du fichier dans le dépôt.

    Returns:
        Contenu brut (bytes) du fichier à ce ref.
    """
    result = subprocess.run(
        ["git", "show", f"{ref}:{filepath}"],
        capture_output=True,
        cwd=repo_path,
    )
    if result.returncode != 0:
        raise subprocess.CalledProcessError(
            result.returncode,
            ["git", "show", f"{ref}:{filepath}"],
            output=result.stdout,
            stderr=result.stderr,
        )
    return result.stdout


_HUNK_HEADER_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@.*")


def get_changed_lines(repo_path: str, old_ref: str, new_ref: str, filepath: str) -> set[int]:
    """Retourne les numéros de ligne modifiées (version nouvelle) d'un fichier.

    Exécute ``git diff -U0 <old_ref> <new_ref> -- <filepath>``, parse les
    en-têtes de hunks et retourne l'ensemble des numéros de ligne (1-based)
    qui ont été modifiés, ajoutés ou supprimés dans la version *new_ref*.

    Args:
        repo_path: Chemin vers le dépôt Git.
        old_ref: Ancien ref (ex: HEAD~1, main, ou identifiant de commit).
        new_ref: Nouveau ref (ex: HEAD).
        filepath: Chemin relatif du fichier dans le dépôt.

    Returns:
        Ensemble (set) des numéros de ligne modifiées dans la nouvelle
        version du fichier.
    """
    result = subprocess.run(
        ["git", "diff", "-U0", old_ref, new_ref, "--", filepath],
        capture_output=True,
        cwd=repo_path,
        text=True,
    )
    if result.returncode != 0:
        raise subprocess.CalledProcessError(
            result.returncode,
            ["git", "diff", "-U0", old_ref, new_ref, "--", filepath],
            output=result.stdout,
            stderr=result.stderr,
        )

    diff_output = result.stdout
    changed: set[int] = set()
    new_line: Optional[int] = None

    for line in diff_output.splitlines():
        if line.startswith("\\"):
            continue

        m = _HUNK_HEADER_RE.match(line)
        if m:
            new_line = int(m.group(1))
            continue

        if new_line is None:
            continue

        if line.startswith("+") and not line.startswith("+++"):
            changed.add(new_line)
            new_line += 1
        elif line.startswith(" "):
            new_line += 1

    return changed
