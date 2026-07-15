"""Tests spécifiques pour l'extraction d'AST par tree-sitter."""


def test_c_function_detection() -> None:
    """Vérifie la détection d'une fonction publique C dans un fichier
    fixtures/before/utils.c."""
    ...


def test_c_static_function_detection() -> None:
    """Vérifie la détection d'une fonction static C dans le même fichier."""
    ...


def test_ast_signature_after_change() -> None:
    """Vérifie que la nouvelle signature (avec paramètre supplémentaire) est
    extraite correctement depuis fixtures/after/utils.c."""
    ...
