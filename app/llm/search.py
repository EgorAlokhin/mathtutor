"""Web grounding via the Brave Search API.

Used only for advanced (Opus-tier) questions, to cross-check facts against the internet.
Returns a small set of {title, url, snippet} results that are injected into the prompt as
SOURCES; the tutor is instructed to cite them or to decline rather than guess.

Implemented with the standard library (urllib) to avoid an extra dependency. Any failure
(no key, network error, rate limit) returns an empty list — grounding is best-effort and the
tutor still answers, just without sources.
"""
from __future__ import annotations

import json
import urllib.parse
import urllib.request
from dataclasses import dataclass

from app.config import settings

_ENDPOINT = "https://api.search.brave.com/res/v1/web/search"


@dataclass(frozen=True)
class Source:
    title: str
    url: str
    snippet: str


def search(query: str, *, count: int = 4, timeout: float = 6.0) -> list[Source]:
    if not settings.has_brave or not query.strip():
        return []
    params = urllib.parse.urlencode({"q": query.strip()[:380], "count": count})
    req = urllib.request.Request(
        f"{_ENDPOINT}?{params}",
        headers={
            "Accept": "application/json",
            "X-Subscription-Token": settings.brave_api_key.strip(),
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception:
        return []

    results = (data.get("web") or {}).get("results") or []
    out: list[Source] = []
    for r in results[:count]:
        out.append(
            Source(
                title=(r.get("title") or "").strip(),
                url=(r.get("url") or "").strip(),
                snippet=(r.get("description") or "").strip(),
            )
        )
    return [s for s in out if s.url]


def format_sources(sources: list[Source]) -> str:
    """Render sources as a SOURCES block to append to the user's question."""
    if not sources:
        return ""
    lines = ["SOURCES (for cross-checking; cite as [n] when used):"]
    for i, s in enumerate(sources, 1):
        snippet = (s.snippet[:280] + "…") if len(s.snippet) > 280 else s.snippet
        lines.append(f"[{i}] {s.title} — {s.url}\n    {snippet}")
    return "\n".join(lines)
