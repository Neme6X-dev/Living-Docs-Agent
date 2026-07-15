"""Génération d'un patch unifié (diff) à partir de la réponse LLM."""

from pathlib import Path


def generate_doc_patch(
    doc_file: Path,
    original_content: str,
    updated_content: str,
) -> str:
    """Produit un diff unifié entre l'ancien et le nouveau contenu de doc.

    Utilise difflib pour créer un patch lisible, applicable avec 'git apply'.

    Retourne le texte du diff.
    """
    ...
