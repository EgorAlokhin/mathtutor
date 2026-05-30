"""High-level tutor orchestration.

`answer_events` is the single entry point used by the chat route. Given a question, prior
turns, and optional subject/topic context, it:

  1. routes the question to a model tier (app/llm/router);
  2. for advanced questions, grounds it with web search (app/llm/search);
  3. streams the answer from Claude (app/llm/client);
  4. independently re-checks any computational claim with SymPy (app/llm/verify).

It yields plain dicts (meta / delta / done / error) that the route serialises as SSE. Keeping
this transport-agnostic makes it trivially unit-testable.
"""
from __future__ import annotations

from typing import Iterable, Iterator

from app.config import settings
from app.llm import attachments as attach
from app.llm import client, search, verify
from app.llm.prompts import build_system_prompt
from app.llm.router import bump_for_attachments, classify
from app.subjects.registry import registry

# Conversation history is capped so the prompt stays bounded and cheap.
_MAX_HISTORY_TURNS = 12


def answer_events(
    question: str,
    *,
    history: Iterable[dict] | None = None,
    subject_slug: str | None = None,
    topic_slug: str | None = None,
    attachments: list[dict] | None = None,
) -> Iterator[dict]:
    question = (question or "").strip()
    files = attach.clean(attachments)
    if not question and not files:
        yield {"type": "error", "message": "Please enter a question or attach a file."}
        return
    if not question:
        question = "Please look at the attached file(s) and help me understand them."

    subject = registry.get(subject_slug) if subject_slug else None
    topic = subject.topic(topic_slug) if (subject and topic_slug) else None

    routing = classify(question, subject=subject, topic=topic)
    if files:
        # Reading an image/PDF reliably needs at least the vision-capable Sonnet tier.
        routing = bump_for_attachments(routing)

    # Ground advanced questions against the web (best-effort).
    sources: list[search.Source] = []
    if routing.tier == "opus" and settings.enable_web_search and settings.has_brave:
        sources = search.search(_search_query(question, subject))

    yield {
        "type": "meta",
        "tier": routing.tier,
        "model": routing.label,
        "reason": routing.reason,
        "sources": [{"title": s.title, "url": s.url} for s in sources],
    }

    if client.get_client() is None:
        yield {
            "type": "error",
            "message": (
                "The tutor is not configured on this server yet (no Anthropic API key). "
                "Add ANTHROPIC_API_KEY to .env to enable answers. Routing and visualizations "
                "still work."
            ),
        }
        return

    system_prompt = build_system_prompt(
        subject.system_prompt if subject else "", web_grounded=bool(sources)
    )
    messages = _build_messages(question, history, sources, files)

    chunks: list[str] = []
    try:
        for delta in client.stream_text(
            model=routing.model,
            tier=routing.tier,
            system_prompt=system_prompt,
            messages=messages,
        ):
            chunks.append(delta)
            yield {"type": "delta", "text": delta}
    except Exception as exc:  # surface, don't crash the stream
        yield {"type": "error", "message": f"The tutor hit an error: {type(exc).__name__}."}
        return

    full = "".join(chunks)
    result = verify.verify(full)
    done: dict = {"type": "done"}
    if result is not None:
        done["verify"] = {"status": result.status, "detail": result.detail}
    yield done


def _search_query(question: str, subject) -> str:
    name = subject.name if subject else "mathematics"
    return f"{question} {name}"


def _build_messages(question: str, history, sources, files) -> list[dict]:
    msgs: list[dict] = []
    for turn in list(history or [])[-_MAX_HISTORY_TURNS:]:
        role = turn.get("role")
        content = (turn.get("content") or "").strip()
        if role in ("user", "assistant") and content:
            msgs.append({"role": role, "content": content})

    text = question
    block = search.format_sources(sources)
    if block:
        text = f"{question}\n\n{block}"

    if files:
        # Mixed content: attachment blocks (images/PDFs) first, then the text + any
        # inlined text-file contents.
        blocks, text_notes = attach.to_blocks(files)
        if text_notes:
            text = f"{text}\n\n{text_notes}"
        blocks.append({"type": "text", "text": text})
        msgs.append({"role": "user", "content": blocks})
    else:
        msgs.append({"role": "user", "content": text})
    return msgs
