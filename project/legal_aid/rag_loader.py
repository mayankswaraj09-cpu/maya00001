"""
RAG context loader.

Supports two sources:
  1. A plain-text context string passed directly at runtime.
  2. One or more .txt / .md files in a context directory (--context-dir).

The combined text is chunked and returned as a single context string
for injection into agent prompts.
"""

import os
import textwrap
from pathlib import Path

_MAX_CONTEXT_CHARS = 6000  # Stay well within token limits per agent call


def load_from_string(raw: str) -> str:
    """Return a trimmed version of an inline context string."""
    return raw.strip()[:_MAX_CONTEXT_CHARS]


def load_from_directory(directory: str) -> str:
    """
    Read all .txt and .md files in `directory` and concatenate their contents.
    Files are sorted alphabetically so loading order is deterministic.
    """
    dir_path = Path(directory)
    if not dir_path.is_dir():
        raise FileNotFoundError(f"Context directory not found: {directory}")

    chunks: list[str] = []
    for path in sorted(dir_path.glob("*.txt")) + sorted(dir_path.glob("*.md")):
        text = path.read_text(encoding="utf-8", errors="ignore").strip()
        if text:
            chunks.append(f"[Source: {path.name}]\n{text}")

    combined = "\n\n".join(chunks)
    if len(combined) > _MAX_CONTEXT_CHARS:
        combined = combined[:_MAX_CONTEXT_CHARS] + "\n\n[Context truncated for token limit]"
    return combined


def build_context(context_string: str = "", context_dir: str = "") -> str:
    """
    Merge inline context string and/or directory-loaded context.
    Returns an empty string if neither is provided (agents will note missing context).
    """
    parts: list[str] = []

    if context_string:
        parts.append(load_from_string(context_string))

    if context_dir:
        try:
            parts.append(load_from_directory(context_dir))
        except FileNotFoundError as exc:
            print(f"  [RAG] Warning: {exc}")

    return "\n\n".join(parts).strip()
