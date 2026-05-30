"""Static-ish pages generated from the subject registry: landing + subject hubs."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse

from app.subjects.registry import registry
from app.templating import templates

router = APIRouter()


@router.get("/", response_class=HTMLResponse)
def landing(request: Request):
    return templates.TemplateResponse(request, "landing.html", {"subjects": registry.all()})


@router.get("/learn/{subject_slug}", response_class=HTMLResponse)
def subject_page(request: Request, subject_slug: str):
    subject = registry.get(subject_slug)
    if subject is None:
        raise HTTPException(status_code=404, detail="Unknown subject")
    return templates.TemplateResponse(request, "subject.html", {"subject": subject})


@router.get("/healthz")
def healthz():
    return JSONResponse(
        {"status": "ok", "subjects": [s.slug for s in registry.all()]}
    )
