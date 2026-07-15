"""Localisation des fichiers de documentation correspondant au code modifié."""

from pathlib import Path
from typing import Optional


def locate_doc_files(
    repo_root: Path,
    source_file: str,
    function_name: str,
) -> list[Path]:
    """Trouve les fichiers de documentation qui référencent une fonction donnée.

    Stratégie :
        1. Cherche un fichier .md de même nom que le fichier source.
        2. Parcourt les fichiers Markdown du projet pour trouver des
           références textuelles à *function_name*.
        3. Retourne une liste ordonnée par pertinence (exact match > partiel).

    Retourne une liste vide si aucun fichier n'est trouvé.
    """
    ...
