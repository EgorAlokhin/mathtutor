"""Optional accounts: username + password only (no email).

Accounts exist solely so chats can be saved and shared. They are never required to use the
tutor or the forum. Sessions are signed cookies (Starlette SessionMiddleware).
"""
from __future__ import annotations

import re

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import Chat, User
from app.security import current_user, hash_password, login_user, logout_user, verify_password
from app.templating import templates

router = APIRouter()

_USERNAME_RE = re.compile(r"^[A-Za-z0-9_.-]{3,40}$")


def _render(request: Request, **ctx):
    user = current_user(request)
    chats = []
    if user:
        db = ctx.pop("_db")
        chats = (
            db.query(Chat)
            .filter(Chat.user_id == user["id"])
            .order_by(Chat.updated_at.desc())
            .all()
        )
    return templates.TemplateResponse(
        request, "account.html", {"user": user, "chats": chats, **ctx}
    )


@router.get("/account", response_class=HTMLResponse)
def account_page(request: Request, db: Session = Depends(get_session)):
    return _render(request, _db=db)


@router.post("/account/register", response_class=HTMLResponse)
def register(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_session),
):
    username = username.strip()
    if not _USERNAME_RE.match(username):
        return _render(request, _db=db, error="Username must be 3-40 chars: letters, digits, . _ -")
    if len(password) < 6:
        return _render(request, _db=db, error="Password must be at least 6 characters.")
    if db.query(User).filter(User.username == username).first():
        return _render(request, _db=db, error="That username is taken.")

    user = User(username=username, password_hash=hash_password(password))
    db.add(user)
    db.commit()
    login_user(request, user)
    return RedirectResponse("/account", status_code=303)


@router.post("/account/login", response_class=HTMLResponse)
def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_session),
):
    user = db.query(User).filter(User.username == username.strip()).first()
    if not user or not verify_password(password, user.password_hash):
        return _render(request, _db=db, error="Wrong username or password.")
    login_user(request, user)
    return RedirectResponse("/account", status_code=303)


@router.post("/account/logout")
def logout(request: Request):
    logout_user(request)
    return RedirectResponse("/", status_code=303)
