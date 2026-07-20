"""Token counting.

Uses ``tiktoken`` when installed (realistic GPT-style counts); otherwise
falls back to a chars/4 heuristic so the whole benchmark runs with zero
third-party dependencies. Both paths are deterministic, which is all the
benchmark needs: it compares strategies against each other, not against a
specific provider's bill.
"""
from __future__ import annotations

try:  # pragma: no cover - optional dependency
    import tiktoken

    _ENC = tiktoken.get_encoding("cl100k_base")
except Exception:  # pragma: no cover
    _ENC = None


def count_tokens(text: str) -> int:
    """Return the token count for *text* (>= 1 for non-empty text)."""
    if not text:
        return 0
    if _ENC is not None:  # pragma: no cover - depends on environment
        return len(_ENC.encode(text))
    return max(1, len(text) // 4)
