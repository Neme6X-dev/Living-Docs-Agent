"""Module trigger — analyse un diff Git pour détecter les fonctions modifiées."""

from .diff_parser import parse_diff, DiffEntry
from .ast_extractor import extract_function_ast

__all__ = ["parse_diff", "DiffEntry", "extract_function_ast"]
