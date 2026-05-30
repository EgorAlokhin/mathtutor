"""Password hashing and session helpers.

Uses PBKDF2-HMAC-SHA256 from the standard library — no native build step (important on
Python 3.14) and no extra dependency. Hashes are stored as ``pbkdf2_sha256$iters$salt$hash``.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets

from fastapi import Request

_ALGO = "pbkdf2_sha256"
_ITERS = 240_000


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), _ITERS)
    return f"{_ALGO}${_ITERS}${salt}${dk.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        algo, iters, salt, digest = stored.split("$")
        if algo != _ALGO:
            return False
        dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), int(iters))
        return hmac.compare_digest(dk.hex(), digest)
    except (ValueError, AttributeError):
        return False


# --- Session helpers (signed cookie via Starlette SessionMiddleware) -------------
def login_user(request: Request, user) -> None:
    request.session["user"] = {"id": user.id, "username": user.username}


def logout_user(request: Request) -> None:
    request.session.pop("user", None)


def current_user(request: Request) -> dict | None:
    try:
        return request.session.get("user")
    except (AssertionError, AttributeError):
        return None
