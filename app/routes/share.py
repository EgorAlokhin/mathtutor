"""Sharing saved chats via a public read-only link (and prefilled email / SMS).

A logged-in user turns on sharing for one of their chats, which mints a random token. Anyone
with the link can view a read-only copy at /s/{token}. The share page offers prefilled mailto:
and sms: links plus copy-to-clipboard, so no email/SMS infrastructure is required.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import Chat
from app.security import current_user
from app.templating import templates

router = APIRouter()


@router.post("/api/chats/{chat_id}/share")
def enable_share(chat_id: int, request: Request, db: Session = Depends(get_session)):
    user = current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Sign in first")
    chat = db.get(Chat, chat_id)
    if not chat or chat.user_id != user["id"]:
        raise HTTPException(status_code=404, detail="Chat not found")
    token = chat.enable_sharing()
    db.commit()
    return {"token": token, "url": f"/s/{token}"}


@router.post("/api/chats/{chat_id}/unshare")
def disable_share(chat_id: int, request: Request, db: Session = Depends(get_session)):
    user = current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Sign in first")
    chat = db.get(Chat, chat_id)
    if not chat or chat.user_id != user["id"]:
        raise HTTPException(status_code=404, detail="Chat not found")
    chat.share_token = None
    db.commit()
    return {"ok": True}


@router.get("/s/{token}", response_class=HTMLResponse)
def view_shared(token: str, request: Request, db: Session = Depends(get_session)):
    chat = db.query(Chat).filter(Chat.share_token == token).first()
    if not chat:
        raise HTTPException(status_code=404, detail="This shared chat does not exist")
    return templates.TemplateResponse(request, "share.html", {"chat": chat})
