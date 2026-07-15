"""Module trigger — détecte les changements d'API publique et notifie l'agent."""

from typing import Any

from .diff_parser import get_changed_lines, get_file_at_ref
from .ast_extractor import extract_symbols


def classify_change(
    repo_path: str,
    old_ref: str,
    new_ref: str,
    filepath: str,
) -> list[dict[str, Any]]:
    """Analyse les changements d'un fichier entre deux refs Git.

    Pour chaque symbole (fonction/méthode) de la version *new_ref*,
    détermine si sa signature ou son corps a été touché par le diff,
    et calcule ``should_notify_doc_agent`` (``True`` uniquement si le
    symbole est public **et** que sa signature a changé).

    Args:
        repo_path: Chemin vers le dépôt Git.
        old_ref: Ancien ref (ex: ``HEAD~1``, ``main``).
        new_ref: Nouveau ref (ex: ``HEAD``).
        filepath: Chemin relatif du fichier dans le dépôt.

    Returns:
        Liste de dictionnaires, un par symbole dans la version *new_ref*,
        contenant les champs du symbole ainsi que :
            - ``signature_touched`` (bool)
            - ``body_touched`` (bool)
            - ``should_notify_doc_agent`` (bool)
    """
    new_content = get_file_at_ref(repo_path, new_ref, filepath)
    changed_lines = get_changed_lines(repo_path, old_ref, new_ref, filepath)

    symbols = extract_symbols(new_content, filepath)

    results: list[dict[str, Any]] = []
    for sym in symbols:
        sig_lines = sym["sig_lines"]
        body_lines = sym["body_lines"]

        sig_start, sig_end = sig_lines
        signature_touched = bool(
            changed_lines & set(range(sig_start, sig_end + 1))
        )

        body_touched = False
        if body_lines is not None:
            b_start, b_end = body_lines
            body_touched = bool(
                changed_lines & set(range(b_start, b_end + 1))
            )

        should_notify = sym["is_public"] and signature_touched

        entry = dict(sym)
        entry["signature_touched"] = signature_touched
        entry["body_touched"] = body_touched
        entry["should_notify_doc_agent"] = should_notify
        results.append(entry)

    return results
