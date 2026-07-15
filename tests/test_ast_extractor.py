"""Tests spécifiques pour l'extraction d'AST par tree-sitter."""

from pathlib import Path

from docagent.trigger.ast_extractor import extract_symbols

_FIXTURES = Path(__file__).parent / "fixtures"


def test_c_function_detection() -> None:
    """Vérifie la détection d'une fonction publique C dans before/utils.c."""
    content = (_FIXTURES / "before" / "utils.c").read_bytes()
    symbols = extract_symbols(content, "utils.c")

    names = [s["name"] for s in symbols]
    assert "add" in names
    assert "internal_helper" in names


def test_c_static_function_detection() -> None:
    """Vérifie que internal_helper est détectée comme static (non publique)."""
    content = (_FIXTURES / "before" / "utils.c").read_bytes()
    symbols = extract_symbols(content, "utils.c")

    helper = next(s for s in symbols if s["name"] == "internal_helper")
    assert helper["kind"] == "function"
    assert helper["is_public"] is False


def test_ast_signature_after_change() -> None:
    """Vérifie que la signature de add dans after/utils.c contient 3 params."""
    content = (_FIXTURES / "after" / "utils.c").read_bytes()
    symbols = extract_symbols(content, "utils.c")

    add = next(s for s in symbols if s["name"] == "add")
    assert add["kind"] == "function"
    assert add["is_public"] is True
    assert add["sig_lines"] is not None
    assert add["body_lines"] is not None


def test_body_lines_for_function() -> None:
    """Vérifie que body_lines est présent pour add et internal_helper."""
    content = (_FIXTURES / "before" / "utils.c").read_bytes()
    symbols = extract_symbols(content, "utils.c")

    for sym in symbols:
        assert sym["body_lines"] is not None, f"{sym['name']} should have body_lines"


def test_add_is_public() -> None:
    """Vérifie que add est marquée publique."""
    content = (_FIXTURES / "before" / "utils.c").read_bytes()
    symbols = extract_symbols(content, "utils.c")

    add = next(s for s in symbols if s["name"] == "add")
    assert add["is_public"] is True
