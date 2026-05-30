"""Pre-made guides: load Markdown files and render them safely with math + Desmos.

Guides live next to their subject (``app/subjects/<subject>/guides/<slug>.md``) so a subject
plugin ships its own content. Each file starts with a small key: value front-matter block:

    ---
    title: Derivatives
    summary: Rates of change, the rules, and why they work.
    difficulty: core
    ---
    ## Markdown body with $math$ and ```desmos``` blocks ...

Markdown would otherwise mangle LaTeX (underscores -> <em>, etc.), so we stash math spans and
```desmos``` blocks behind placeholders, run Markdown, then restore them. KaTeX renders the
math in the browser; desmos.js turns the placeholders into live calculators.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from html import escape
from pathlib import Path

import markdown as _md

from app.subjects.registry import registry

_FRONT_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.S)
_DESMOS_RE = re.compile(r"```desmos\s*(\{.*?\})\s*```", re.S)
_DISPLAY_MATH_RE = re.compile(r"\$\$.+?\$\$", re.S)
_INLINE_MATH_RE = re.compile(r"\$[^\$\n]+?\$")


@dataclass(frozen=True)
class Guide:
    slug: str
    title: str
    summary: str
    difficulty: str
    html: str


def _parse_front_matter(raw: str) -> tuple[dict[str, str], str]:
    meta: dict[str, str] = {}
    m = _FRONT_RE.match(raw)
    body = raw
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip().lower()] = v.strip()
        body = raw[m.end():]
    return meta, body


def render_markdown(body: str) -> str:
    """Public entry: Markdown -> HTML with math + Desmos blocks preserved."""
    return _render_markdown(body)


def _render_markdown(body: str) -> str:
    stash: dict[str, str] = {}

    def keep(s: str) -> str:
        key = f"\x00STASH{len(stash)}\x00"
        stash[key] = s
        return key

    # 1) Desmos blocks -> a placeholder div the front-end will hydrate.
    def desmos_sub(m: re.Match) -> str:
        try:
            data = json.dumps(json.loads(m.group(1)))
        except json.JSONDecodeError:
            return keep("")
        div = f'<div class="desmos-embed" data-desmos="{escape(data, quote=True)}"></div>'
        return keep(div)

    body = _DESMOS_RE.sub(desmos_sub, body)
    # 2) Protect math so Markdown leaves it untouched (restored verbatim for KaTeX).
    body = _DISPLAY_MATH_RE.sub(lambda m: keep(m.group(0)), body)
    body = _INLINE_MATH_RE.sub(lambda m: keep(m.group(0)), body)

    html = _md.markdown(body, extensions=["extra", "sane_lists", "toc"])

    for key, val in stash.items():
        html = html.replace(key, val)
    return html


def load_guide(subject_slug: str, slug: str) -> Guide | None:
    subject = registry.get(subject_slug)
    if subject is None:
        return None
    path = subject.guides_dir / f"{slug}.md"
    if not path.is_file() or not _safe(slug):
        return None
    raw = path.read_text(encoding="utf-8")
    meta, body = _parse_front_matter(raw)
    return Guide(
        slug=slug,
        title=meta.get("title", slug.replace("-", " ").title()),
        summary=meta.get("summary", ""),
        difficulty=meta.get("difficulty", "core"),
        html=_render_markdown(body),
    )


def _safe(slug: str) -> bool:
    return bool(re.fullmatch(r"[a-z0-9-]+", slug))
