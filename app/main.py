"""FastAPI application factory.

Routers are mounted from app/routes/*. New subjects are picked up automatically by
the registry, so this file rarely changes when the site grows.
"""
from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app.config import settings
from app.subjects.registry import registry

BASE_DIR = Path(__file__).resolve().parent


def create_app() -> FastAPI:
    registry.discover()

    app = FastAPI(title=settings.app_name, docs_url="/api/docs", redoc_url=None)
    app.add_middleware(
        SessionMiddleware,
        secret_key=settings.session_secret,
        same_site="lax",
        https_only=False,
    )
    app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

    # Routers (added milestone by milestone).
    from app.routes import pages

    app.include_router(pages.router)

    return app


app = create_app()
