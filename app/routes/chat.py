"""The AI tutor: the chat page, the streaming answer endpoint, and chat persistence.

Answers stream over Server-Sent Events so the student sees text as it is generated. Saving is
deliberately decoupled from streaming: anonymous users keep history in their browser (no limit,
nothing stored server-side); logged-in users additionally POST each turn to the chat-history
endpoints below so their conversations persist and can be shared.
"""
from __future__ import annotations

import json

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from sqlalchemy.orm import Session

from app.db import get_session
from app.llm.tutor import answer_events
from app.models import Chat, Message
from app.security import current_user
from app.subjects.registry import registry
from app.templating import templates

router = APIRouter()


@router.get("/chat", response_class=HTMLResponse)
def chat_page(request: Request, subject: str = "math", topic: str | None = None):
    subj = registry.get(subject) or registry.get("math")
    topic_obj = subj.topic(topic) if (subj and topic) else None
    return templates.TemplateResponse(
        request,
        "chat.html",
        {"subject": subj, "topic": topic_obj, "subjects": registry.all()},
    )


@router.post("/api/chat")
async def api_chat(request: Request):
    """Stream a tutor answer as SSE. Body: {question, history, subject, topic}."""
    try:
        body = await request.json()
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON body")

    question = body.get("question", "")
    history = body.get("history") or []
    subject_slug = body.get("subject") or "math"
    topic_slug = body.get("topic")
    attachments = body.get("attachments") or []

    def event_stream():
        try:
            for event in answer_events(
                question,
                history=history,
                subject_slug=subject_slug,
                topic_slug=topic_slug,
                attachments=attachments,
            ):
                yield f"data: {json.dumps(event)}\n\n"
        except Exception as exc:  # last-resort guard
            yield f"data: {json.dumps({'type': 'error', 'message': type(exc).__name__})}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


# --- Chat persistence (logged-in users only) -------------------------------------
def _require_user(request: Request) -> dict:
    user = current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Sign in to save chats")
    return user


@router.get("/api/chats")
def list_chats(request: Request, db: Session = Depends(get_session)):
    user = _require_user(request)
    chats = (
        db.query(Chat)
        .filter(Chat.user_id == user["id"])
        .order_by(Chat.updated_at.desc())
        .all()
    )
    return [
        {"id": c.id, "title": c.title, "subject": c.subject_slug,
         "share_token": c.share_token, "updated_at": c.updated_at.isoformat()}
        for c in chats
    ]


@router.post("/api/chats")
async def create_chat(request: Request, db: Session = Depends(get_session)):
    user = _require_user(request)
    body = await request.json()
    chat = Chat(
        user_id=user["id"],
        title=(body.get("title") or "New chat")[:160],
        subject_slug=(body.get("subject") or "math")[:40],
    )
    db.add(chat)
    db.commit()
    return {"id": chat.id}


@router.get("/api/chats/{chat_id}")
def get_chat(chat_id: int, request: Request, db: Session = Depends(get_session)):
    user = _require_user(request)
    chat = db.get(Chat, chat_id)
    if not chat or chat.user_id != user["id"]:
        raise HTTPException(status_code=404, detail="Chat not found")
    return {
        "id": chat.id,
        "title": chat.title,
        "subject": chat.subject_slug,
        "messages": [{"role": m.role, "content": m.content, "model": m.model} for m in chat.messages],
    }


@router.post("/api/chats/{chat_id}/messages")
async def add_message(chat_id: int, request: Request, db: Session = Depends(get_session)):
    user = _require_user(request)
    chat = db.get(Chat, chat_id)
    if not chat or chat.user_id != user["id"]:
        raise HTTPException(status_code=404, detail="Chat not found")
    body = await request.json()
    role = body.get("role")
    content = (body.get("content") or "").strip()
    if role not in ("user", "assistant") or not content:
        raise HTTPException(status_code=400, detail="Bad message")
    db.add(Message(chat_id=chat.id, role=role, content=content, model=body.get("model")))
    # First user message becomes the chat title.
    if role == "user" and chat.title == "New chat":
        chat.title = content[:80]
    db.commit()
    return JSONResponse({"ok": True})
