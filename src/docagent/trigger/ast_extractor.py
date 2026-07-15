"""Extraction d'AST par tree-sitter pour les langages C et C++."""

from pathlib import Path
from typing import Any, Optional

import tree_sitter_c
import tree_sitter_cpp
from tree_sitter._binding import Language, Node, Parser

from ._lang import _make_language


_C_LANG: Optional[Language] = None
_CPP_LANG: Optional[Language] = None


def _get_c_lang() -> Language:
    global _C_LANG
    if _C_LANG is None:
        _C_LANG = _make_language(tree_sitter_c.language())
    return _C_LANG


def _get_cpp_lang() -> Language:
    global _CPP_LANG
    if _CPP_LANG is None:
        _CPP_LANG = _make_language(tree_sitter_cpp.language())
    return _CPP_LANG


_C_EXTENSIONS = frozenset({".c", ".h"})
_CPP_EXTENSIONS = frozenset({".cpp", ".hpp", ".cc", ".cxx", ".hxx"})


def _lang_for_file(filepath: str) -> Language:
    ext = Path(filepath).suffix.lower()
    if ext in _CPP_EXTENSIONS:
        return _get_cpp_lang()
    return _get_c_lang()


def extract_symbols(content: bytes, filepath: str) -> list[dict[str, Any]]:
    """Parse un fichier source et extrait la liste des symboles (fonctions/méthodes).

    Pour chaque symbole, retourne un dictionnaire avec les clés :
        - ``name`` : nom du symbole.
        - ``kind`` : ``"function"`` pour les fonctions C, ``"method"`` pour
          les méthodes de classe C++.
        - ``is_public`` : ``True`` si la fonction C n'a pas de ``static``,
          ou si la méthode C++ est sous un bloc ``public:``.
        - ``sig_lines`` : tuple ``(start, end)`` (1-based) de la signature
          UNIQUEMENT (pas le corps). Pour les prototypes .h, c'est la ligne
          de déclaration avec ``body_lines = None``.
        - ``body_lines`` : tuple ``(start, end)`` (1-based) du corps, ou
          ``None`` pour les prototypes.

    Les numéros de ligne sont *0-based* dans l'AST tree-sitter mais sont
    convertis en *1-based* dans la valeur retournée.

    Args:
        content: Contenu brut (bytes) du fichier source.
        filepath: Chemin du fichier (utilisé pour déterminer C ou C++).

    Returns:
        Liste ordonnée des symboles extraits, dans l'ordre d'apparition.
    """
    lang = _lang_for_file(filepath)
    parser = Parser()
    parser.language = lang
    tree = parser.parse(content)
    root = tree.root_node

    symbols: list[dict[str, Any]] = []
    _extract_from_node(root, content, filepath, symbols, inside_class=False)
    return symbols


def _extract_from_node(
    node: Node,
    content: bytes,
    filepath: str,
    symbols: list[dict[str, Any]],
    inside_class: bool,
) -> None:
    """Parcourt récursivement l'AST et remplit *symbols*."""

    if node.type == "function_definition":
        sym = _build_function_symbol(node, content, inside_class)
        if sym is not None:
            symbols.append(sym)
        return

    if node.type == "declaration":
        sym = _build_prototype_symbol(node, content)
        if sym is not None:
            symbols.append(sym)
        return

    if node.type == "class_specifier":
        _extract_class_methods(node, content, filepath, symbols)
        return

    for child in node.children:
        _extract_from_node(child, content, filepath, symbols, inside_class)


def _build_function_symbol(
    node: Node,
    content: bytes,
    inside_class: bool,
) -> Optional[dict[str, Any]]:
    """Construit le dictionnaire symbole pour un noeud function_definition."""
    declarator = _child_of_type(node, "function_declarator")
    if declarator is None:
        return None

    name_node = _name_node(declarator)
    if name_node is None:
        return None

    name = _text(content, name_node)
    if not name:
        return None

    has_static = any(
        ch.type == "storage_class_specifier" for ch in node.children
    )
    body = _child_of_type(node, "compound_statement")

    kind = "method" if inside_class else "function"
    is_public = (not has_static) if not inside_class else True

    sig_end = body.start_byte if body is not None else node.end_byte
    sig_start = node.start_byte
    sig_end_line = _byte_to_line(content, sig_end)
    sig_start_line = _byte_to_line(content, sig_start)

    body_lines: Optional[tuple[int, int]] = None
    if body is not None:
        body_lines = (
            _byte_to_line(content, body.start_byte),
            _byte_to_line(content, body.end_byte),
        )

    return {
        "name": name,
        "kind": kind,
        "is_public": is_public,
        "sig_lines": (sig_start_line, sig_end_line),
        "body_lines": body_lines,
    }


def _build_prototype_symbol(
    node: Node,
    content: bytes,
) -> Optional[dict[str, Any]]:
    """Construit le symbole pour une déclaration de prototype en .h.

    Les prototypes n'ont pas de ``compound_statement``.
    On ignore les déclarations avec initialiseur (variables).
    """
    declarator = _child_of_type(node, "function_declarator")
    if declarator is None:
        return None

    name_node = _name_node(declarator)
    if name_node is None:
        return None

    name = _text(content, name_node)
    if not name:
        return None

    line = _byte_to_line(content, node.start_byte)

    has_static = any(
        ch.type == "storage_class_specifier"
        for ch in node.children
    )

    return {
        "name": name,
        "kind": "function",
        "is_public": not has_static,
        "sig_lines": (line, line),
        "body_lines": None,
    }


def _extract_class_methods(
    node: Node,
    content: bytes,
    filepath: str,
    symbols: list[dict[str, Any]],
) -> None:
    """Extrait les méthodes depuis un bloc class_specifier.

    Parcourt les enfants du ``field_declaration_list`` pour suivre
    les ``access_specifier`` et déterminer la visibilité.
    """
    field_list = _child_of_type(node, "field_declaration_list")
    if field_list is None:
        return

    current_access = "private"

    for child in field_list.children:
        if child.type == "access_specifier":
            text = _text(content, child)
            if text == "public":
                current_access = "public"
            elif text == "private":
                current_access = "private"
            elif text == "protected":
                current_access = "protected"
        elif child.type == "function_definition":
            sym = _build_function_symbol(child, content, inside_class=True)
            if sym is not None:
                sym["is_public"] = current_access == "public"
                symbols.append(sym)
        elif child.type == "declaration":
            sym = _build_prototype_symbol(child, content)
            if sym is not None:
                sym["is_public"] = current_access == "public"
                symbols.append(sym)
        elif child.type in ("{", "}"):
            continue
        else:
            _extract_from_node(
                child, content, filepath, symbols, inside_class=True
            )


def _child_of_type(node: Node, typ: str) -> Optional[Node]:
    for child in node.children:
        if child.type == typ:
            return child
    return None


def _name_node(declarator: Node) -> Optional[Node]:
    for child in declarator.children:
        if child.type in ("identifier", "field_identifier"):
            return child
    return None


def _text(content: bytes, node: Node) -> str:
    return content[node.start_byte : node.end_byte].decode("utf-8", errors="replace")


def _byte_to_line(content: bytes, byte_offset: int) -> int:
    """Convertit un offset byte en numéro de ligne 1-based."""
    return content[:byte_offset].count(b"\n") + 1
