"""
Tests for POST /api/templates/suggest-verticals.

Only tests the input validation path (400 for missing/empty description).
Does not test the LLM call itself.
"""

import os
import sys
import json

import pytest
import pytest_asyncio
from unittest import mock

os.environ.setdefault("OPENAI_API_KEY", "test-placeholder")
# Mock optional/missing dependencies before importing api.py
_pm = mock.MagicMock()
_pm.__version__ = "0.0.13"
sys.modules.setdefault("python_multipart", _pm)
_multipart_mock = mock.MagicMock()
_multipart_mock.__version__ = "0.0.13"
_multipart_mock.multipart.parse_options_header = mock.MagicMock()
sys.modules.setdefault("multipart", _multipart_mock)
sys.modules.setdefault("multipart.multipart", _multipart_mock.multipart)
sys.modules.setdefault("anthropic", mock.MagicMock())
sys.modules.setdefault("stripe", mock.MagicMock())
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import web.database as db_module
from web.database import init_db

pytestmark = pytest.mark.asyncio


# =============================================================================
# Fixture — temp DB + authenticated request stub
# =============================================================================

@pytest_asyncio.fixture
async def db(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"
    monkeypatch.setattr(db_module, "DB_PATH", db_path)
    await init_db()
    yield db_path


def _make_request(body: dict | None, authenticated: bool = True):
    """Build a minimal mock Request for the suggest_verticals endpoint."""
    req = mock.AsyncMock()
    req.cookies = {"session": "test"} if authenticated else {}

    async def fake_json():
        if body is None:
            raise ValueError("no body")
        return body

    req.json = fake_json
    return req


# =============================================================================
# Auth patch helper
# =============================================================================

def _patch_auth(authenticated: bool):
    return mock.patch(
        "web.routes.api.is_authenticated",
        return_value=authenticated,
    )


# =============================================================================
# Tests
# =============================================================================

@pytest.mark.asyncio
async def test_suggest_verticals_missing_description(db):
    """Returns 400 when description key is absent from body."""
    from web.routes.api import suggest_verticals
    req = _make_request({})
    with _patch_auth(True):
        resp = await suggest_verticals(req)
    assert resp.status_code == 400
    data = json.loads(resp.body)
    assert "description" in data["error"].lower()


@pytest.mark.asyncio
async def test_suggest_verticals_empty_description(db):
    """Returns 400 when description is an empty string."""
    from web.routes.api import suggest_verticals
    req = _make_request({"description": "   "})
    with _patch_auth(True):
        resp = await suggest_verticals(req)
    assert resp.status_code == 400
    data = json.loads(resp.body)
    assert "description" in data["error"].lower()


@pytest.mark.asyncio
async def test_suggest_verticals_unauthenticated(db):
    """Returns 401 when not authenticated."""
    from web.routes.api import suggest_verticals
    from fastapi import HTTPException
    req = _make_request({"description": "Deep tech climate fund"})
    with _patch_auth(False):
        with pytest.raises(HTTPException) as exc_info:
            await suggest_verticals(req)
    assert exc_info.value.status_code == 401


@pytest.mark.asyncio
async def test_suggest_verticals_invalid_json(db):
    """Returns 400 when request body is not valid JSON."""
    from web.routes.api import suggest_verticals
    req = mock.AsyncMock()
    req.cookies = {"session": "test"}

    async def bad_json():
        raise ValueError("bad json")

    req.json = bad_json
    with _patch_auth(True):
        resp = await suggest_verticals(req)
    assert resp.status_code == 400
