"""Thin wrapper around the Anthropic SDK.

Centralises client construction, prompt caching, streaming, and the per-tier thinking
config so the rest of the app never touches the SDK directly. All calls are best-effort:
if no key is configured, ``get_client`` returns ``None`` and callers fall back to an
explicit "tutor offline" message rather than crashing.
"""
from __future__ import annotations

from functools import lru_cache
from typing import Iterator

from app.config import settings

# Output caps by tier (streaming, so generous ceilings are safe).
_MAX_TOKENS = {"haiku": 1500, "sonnet": 2400, "opus": 4000}


@lru_cache(maxsize=1)
def get_client():
    """Return a cached Anthropic client, or None if unconfigured/unavailable."""
    if not settings.has_anthropic:
        return None
    try:
        import anthropic

        return anthropic.Anthropic(
            api_key=settings.anthropic_api_key,
            timeout=settings.request_timeout_s,
            max_retries=2,
        )
    except Exception:
        return None


def _system_blocks(system_prompt: str) -> list[dict]:
    """System prompt as a cacheable text block (frozen prefix -> prompt caching)."""
    return [
        {
            "type": "text",
            "text": system_prompt,
            "cache_control": {"type": "ephemeral"},
        }
    ]


def stream_text(
    *,
    model: str,
    tier: str,
    system_prompt: str,
    messages: list[dict],
) -> Iterator[str]:
    """Yield text deltas from Claude. Raises if the client is unavailable."""
    client = get_client()
    if client is None:
        raise RuntimeError("Anthropic client unavailable (no API key).")

    kwargs: dict = {
        "model": model,
        "max_tokens": _MAX_TOKENS.get(tier, 2400),
        "system": _system_blocks(system_prompt),
        "messages": messages,
    }
    # Adaptive thinking on the Opus tier improves proofs/analysis; cheap tiers skip it.
    if tier == "opus":
        kwargs["thinking"] = {"type": "adaptive"}

    with client.messages.stream(**kwargs) as stream:
        for delta in stream.text_stream:
            if delta:
                yield delta
