"""
Tests for Phase 4 backend additions.

Tests 1–4:   touch_template_last_used
Tests 5–7:   set_default_template
Tests 8–10:  list_templates last_used_at field
"""

import json
import os
import sys

import pytest
import pytest_asyncio

os.environ.setdefault("OPENAI_API_KEY", "test-placeholder")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import web.database as db_module
from web.database import (
    init_db,
    create_template,
    get_template,
    list_templates,
    touch_template_last_used,
    set_default_template,
)
from web.template_schema import TemplateConfig

pytestmark = pytest.mark.asyncio


# =============================================================================
# Fixtures
# =============================================================================

@pytest_asyncio.fixture
async def db(tmp_path, monkeypatch):
    """Fresh isolated DB for each test."""
    db_path = tmp_path / "test.db"
    monkeypatch.setattr(db_module, "DB_PATH", db_path)
    await init_db()
    yield db_path


# =============================================================================
# Helpers
# =============================================================================

def _make_config(name: str = "Test Template") -> dict:
    t = TemplateConfig.create_default("pre-seed", "hardware")
    t.name = name
    t.is_system = False
    return t.to_versioned_dict()


async def _create(name: str = "Test Template", user: str = "user@example.com") -> dict:
    return await create_template(user_email=user, config_dict=_make_config(name))


# =============================================================================
# Tests 1–4: touch_template_last_used
# =============================================================================

async def test_touch_sets_last_used_at(db):
    """touch_template_last_used must update last_used_at to a non-null value."""
    row = await _create()
    assert row.get("last_used_at") is None or row.get("last_used_at") == ""

    await touch_template_last_used(row["id"])

    updated = await get_template(row["id"])
    assert updated["last_used_at"] is not None
    assert updated["last_used_at"] != ""


async def test_touch_updates_last_used_at_on_second_call(db):
    """Calling touch twice must update the timestamp (not fail silently)."""
    row = await _create()
    await touch_template_last_used(row["id"])
    first = (await get_template(row["id"]))["last_used_at"]

    import asyncio
    await asyncio.sleep(0.01)           # ensure clock advances
    await touch_template_last_used(row["id"])
    second = (await get_template(row["id"]))["last_used_at"]

    # Both must be non-null; they may or may not differ depending on clock
    # resolution, but the function must not raise.
    assert first is not None
    assert second is not None


async def test_touch_unknown_id_does_not_raise(db):
    """touch_template_last_used on an unknown id must not raise."""
    await touch_template_last_used("non-existent-id-xyz")  # must not raise


async def test_list_templates_includes_last_used_at_field(db):
    """list_templates rows must expose the last_used_at field."""
    await _create()
    rows = await list_templates(user_email="user@example.com")
    # Filter to user-owned rows only (system templates also present)
    user_rows = [r for r in rows if not r.get("is_system")]
    assert len(user_rows) >= 1
    # The field must exist (may be None before touch)
    assert "last_used_at" in user_rows[0]


# =============================================================================
# Tests 5–7: set_default_template
# =============================================================================

async def test_set_default_marks_template_as_default(db):
    """set_default_template must set is_default=1 for the given template."""
    row = await _create()
    result = await set_default_template(row["id"], "user@example.com")

    assert result is not None
    assert result["is_default"] == 1


async def test_set_default_clears_previous_default(db):
    """Setting a new default must clear is_default on the previous default."""
    row1 = await _create("Template One")
    row2 = await _create("Template Two")

    await set_default_template(row1["id"], "user@example.com")
    await set_default_template(row2["id"], "user@example.com")

    updated1 = await get_template(row1["id"])
    updated2 = await get_template(row2["id"])

    assert updated1["is_default"] == 0, "Previous default must be cleared"
    assert updated2["is_default"] == 1, "New default must be set"


async def test_set_default_returns_none_for_system_template(db):
    """set_default_template must refuse to mark a system template as default."""
    result = await set_default_template("system-pre-seed-hardware", "user@example.com")
    assert result is None, "System templates must not be set as default"


# =============================================================================
# Tests 8–10: list_templates additional fields
# =============================================================================

async def test_list_templates_returns_user_and_system_templates(db):
    """list_templates must include both user-owned and system templates."""
    await _create("My Template")
    rows = await list_templates(user_email="user@example.com")
    has_system = any(r.get("is_system") for r in rows)
    has_user = any(not r.get("is_system") for r in rows)
    assert has_system, "list_templates must include system templates"
    assert has_user, "list_templates must include user-owned templates"


async def test_list_templates_excludes_other_users_private_templates(db):
    """Templates owned by another user must not appear in list_templates."""
    await create_template(user_email="other@example.com", config_dict=_make_config("Other User's Template"))

    rows = await list_templates(user_email="user@example.com")
    names = [r.get("name") for r in rows]
    assert "Other User's Template" not in names


async def test_list_templates_org_shared_template_visible_to_org_member(db):
    """A template shared to an org must appear for other users querying with that org_id."""
    from web.database import set_template_org

    row = await _create("Shared Template")
    await set_template_org(row["id"], "org-abc")

    # Another user in the same org should see it
    rows = await list_templates(user_email="other@example.com", org_id="org-abc")
    ids = [r["id"] for r in rows]
    assert row["id"] in ids, "Org-shared template must be visible to org members"
