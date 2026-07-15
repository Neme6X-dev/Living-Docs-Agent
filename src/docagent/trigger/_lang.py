"""Internal helper — build a tree_sitter Language from a grammar capsule.

tree-sitter 0.22 uses a PyCapsule API that needs a low-level pointer
extraction to build a Language object.
"""

import ctypes
from tree_sitter._binding import Language


def _make_language(capsule) -> Language:
    """Convert a grammar PyCapsule to a tree_sitter Language instance."""
    PyCapsule_GetPointer = ctypes.pythonapi.PyCapsule_GetPointer
    PyCapsule_GetPointer.restype = ctypes.c_void_p
    PyCapsule_GetPointer.argtypes = [ctypes.py_object, ctypes.c_char_p]
    ptr = PyCapsule_GetPointer(capsule, b"tree_sitter.Language")
    return Language(ptr)
