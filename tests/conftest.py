"""Test fixtures: isolate the DB to a temp file and expose a TestClient.

Environment is set BEFORE any app import so pydantic-settings picks up the temp database
and a throwaway session secret. No Anthropic/Brave keys are set, so the LLM and web-search
paths are exercised only through their offline/degraded branches (no network, no cost).
"""
from __future__ import annotations

import os
import tempfile

_tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_tmp.close()
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp.name}"
os.environ["SESSION_SECRET"] = "test-secret-please-ignore"
os.environ["ANTHROPIC_API_KEY"] = ""
os.environ["BRAVE_API_KEY"] = ""

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture()
def client() -> TestClient:
    return TestClient(app)
