"""Community forum: ask and answer questions. No account required to post or reply.

Full-text search is backed by SQLite FTS5 (see app/db.py). On non-SQLite backends it falls
back to a simple LIKE query so the feature still works.
"""
from __future__ import annotations

import re

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db import get_session, is_sqlite
from app.models import ForumPost, ForumReply
from app.security import current_user
from app.subjects.registry import registry
from app.templating import templates

router = APIRouter()

_DEFAULT_AUTHOR = "Anonymous"
_TOKEN_RE = re.compile(r"\w+")


def _author(request: Request, submitted: str | None) -> str:
    submitted = (submitted or "").strip()
    if submitted:
        return submitted[:40]
    user = current_user(request)
    return user["username"] if user else _DEFAULT_AUTHOR


def _fts_match(q: str) -> str | None:
    tokens = _TOKEN_RE.findall(q.lower())
    if not tokens:
        return None
    return " OR ".join(f'"{t}"*' for t in tokens)


def _search(db: Session, q: str, limit: int = 50) -> list[ForumPost]:
    match = _fts_match(q)
    if not match:
        return []
    if is_sqlite():
        rows = db.execute(
            text("SELECT rowid FROM forum_fts WHERE forum_fts MATCH :m ORDER BY rank LIMIT :lim"),
            {"m": match, "lim": limit},
        ).all()
        ids = [r[0] for r in rows]
        if not ids:
            return []
        posts = db.query(ForumPost).filter(ForumPost.id.in_(ids)).all()
        order = {pid: i for i, pid in enumerate(ids)}
        return sorted(posts, key=lambda p: order.get(p.id, 1e9))
    like = f"%{q.strip()}%"
    return (
        db.query(ForumPost)
        .filter(ForumPost.title.ilike(like) | ForumPost.body.ilike(like))
        .order_by(ForumPost.created_at.desc())
        .limit(limit)
        .all()
    )


@router.get("/forum", response_class=HTMLResponse)
def forum_index(request: Request, q: str = "", db: Session = Depends(get_session)):
    if q.strip():
        posts = _search(db, q)
    else:
        posts = db.query(ForumPost).order_by(ForumPost.created_at.desc()).limit(50).all()
    return templates.TemplateResponse(
        request, "forum.html", {"posts": posts, "q": q, "subjects": registry.all()}
    )


@router.get("/forum/new", response_class=HTMLResponse)
def forum_new(request: Request):
    return templates.TemplateResponse(
        request, "forum_new.html", {"subjects": registry.all()}
    )


@router.post("/forum")
def forum_create(
    request: Request,
    title: str = Form(...),
    body: str = Form(""),
    subject: str = Form("math"),
    author: str = Form(""),
    db: Session = Depends(get_session),
):
    title = title.strip()
    if not title:
        return RedirectResponse("/forum/new", status_code=303)
    post = ForumPost(
        title=title[:200],
        body=body.strip(),
        subject_slug=(subject or "math")[:40],
        author_name=_author(request, author),
    )
    db.add(post)
    db.commit()
    return RedirectResponse(f"/forum/{post.id}", status_code=303)


@router.get("/forum/{post_id}", response_class=HTMLResponse)
def forum_post(post_id: int, request: Request, db: Session = Depends(get_session)):
    post = db.get(ForumPost, post_id)
    if not post:
        return RedirectResponse("/forum", status_code=303)
    return templates.TemplateResponse(request, "forum_post.html", {"post": post})


@router.post("/forum/{post_id}/reply")
def forum_reply(
    post_id: int,
    request: Request,
    body: str = Form(...),
    author: str = Form(""),
    db: Session = Depends(get_session),
):
    post = db.get(ForumPost, post_id)
    if post and body.strip():
        db.add(
            ForumReply(
                post_id=post.id,
                body=body.strip(),
                author_name=_author(request, author),
            )
        )
        db.commit()
    return RedirectResponse(f"/forum/{post_id}", status_code=303)


@router.get("/api/forum/search")
def forum_search_api(q: str, db: Session = Depends(get_session)):
    posts = _search(db, q)
    return [
        {"id": p.id, "title": p.title, "subject": p.subject_slug,
         "replies": len(p.replies)}
        for p in posts
    ]
