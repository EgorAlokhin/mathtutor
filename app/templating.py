"""Shared Jinja2 template environment with site-wide globals."""
from __future__ import annotations

from pathlib import Path

from fastapi import Request
from fastapi.templating import Jinja2Templates
from markupsafe import Markup

from app.config import settings
from app.subjects.registry import registry

_TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"

templates = Jinja2Templates(directory=str(_TEMPLATES_DIR))


def current_user(request: Request) -> dict | None:
    """The logged-in user dict ({'id', 'username'}), or None for anonymous use.

    Accounts are optional everywhere; this simply reads the signed session cookie.
    """
    try:
        return request.session.get("user")
    except (AssertionError, AttributeError):
        return None


def render_answer(text: str) -> Markup:
    """Render a stored tutor answer to safe HTML (Markdown + math + Desmos embeds).

    Used on the read-only shared-chat page. The verify directive is stripped first so the
    student never sees the internal self-check block.
    """
    from app.guides import render_markdown
    from app.llm.verify import strip_directive

    return Markup(render_markdown(strip_directive(text or "")))


templates.env.globals.update(
    app_name=settings.app_name,
    desmos_api_key=settings.desmos_api_key,
    get_subjects=registry.all,
    current_user=current_user,
    render_answer=render_answer,
)
