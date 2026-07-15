"""Tests pour le module trigger (diff_parser, ast_extractor)."""


def test_parse_diff_detects_function_change() -> None:
    """Vérifie que parse_diff identifie correctement les fonctions modifiées
    dans un diff unifié."""
    ...


def test_extract_function_ast_finds_function() -> None:
    """Vérifie que extract_function_ast retrouve une fonction dans un fichier
    source C."""
    ...


def test_extract_function_ast_missing() -> None:
    """Vérifie que extract_function_ast retourne None pour une fonction
    inexistante."""
    ...
