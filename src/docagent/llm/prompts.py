"""Construction des prompts envoyés au LLM."""

from docagent.trigger.diff_parser import DiffEntry


def build_doc_patch_prompt(
    diff_entry: DiffEntry,
    old_ast: dict,
    new_ast: dict,
    existing_doc: str,
) -> str:
    """Construit le prompt à destination du LLM.

    Ingrédients :
        - La signature avant / après de la fonction modifiée.
        - L'AST avant / après (pour comprendre les changements structurels).
        - Le contenu actuel du fichier de documentation.
        - Consignes de format (markdown, patch unifié).

    Retourne une chaîne de caractères prête à être envoyée à Gemini.
    """
    ...
