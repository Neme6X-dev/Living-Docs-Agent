"""Module LLM — interaction avec l'API Gemini pour produire des patches de doc."""

from .gemini_client import GeminiClient
from .prompts import build_doc_patch_prompt

__all__ = ["GeminiClient", "build_doc_patch_prompt"]
