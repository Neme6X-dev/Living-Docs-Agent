"""Extraction d'AST par tree-sitter pour les langages C et C++."""

from pathlib import Path
from typing import Optional


def extract_function_ast(
    file_path: Path,
    function_name: str,
) -> Optional[dict]:
    """Parse un fichier source C/C++ avec tree-sitter et extrait l'AST
    d'une fonction spécifique.

    Retourne un dictionnaire avec les clés :
        - 'name' : nom de la fonction.
        - 'signature' : texte complet de la signature.
        - 'body' : texte complet du corps.
        - 'ast' : arbre syntaxique brut (optionnel).

    Retourne None si la fonction n'est pas trouvée.
    """
    ...
