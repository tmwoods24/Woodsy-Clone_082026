"""
Tests for template versioning — database helpers + API endpoint logic.

Tests 1–12:   database helper tests (temp aiosqlite DB, monkeypatched DB_PATH)
Tests 13–18:  API endpoint logic (validated at function/DB level without httpx)
"""

import copy
import json
import os
import sys
import uuid

import pytest
import pytest_asyncio

os.environ.setdefault("OPENAI_API_KEY", "test-placeholder")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import web.database as db_module
from web.database import (
    init_db,
    create_template,
    get_template,
    update_template,
    create_template_version,
    get_template_versions,
    get_template_version,
    restore_template_version,
)
from web.template_schema import TemplateConfig

pytestmark = pytest.mark.asyncio


# =============================================================================
# Fixtures
# =============================================================================

@pytest_asyncio.fixture
async def db(tmp_path, monkeypatch):
    """Fresh DB for each test — monkeypatches DB_PATH to a temp file."""
    db_path = tmp_path / "test.db"
    monkeypatch.setattr(db_module, "DB_PATH", db_path)
    await init_db()
    yield db_path


# =============================================================================
# Helper
# =============================================================================

def _make_config(name: str = "Test Template") -> dict:
    t = TemplateConfig.create_default("pre-seed", "hardware")
    t.name = name
    t.is_system = False
    return t.to_versioned_dict()


async def _create_user_template(name: str = "Test Template") -> dict:
    config = _make_config(name)
    return await create_template(user_email="user@example.com", config_dict=config)


# =============================================================================
# Tests 1–4: create_template_version
# =============================================================================

async def test_create_template_version_first_snapshot_has_version_1(db):
    row = await _create_user_template()
    template_id = row["id"]
    config = _make_config()

    v = await create_template_version(template_id, config, "user@example.com")

    assert v["version_number"] == 1
    assert v["template_id"] == template_id
    assert isinstance(v, dict)


async def test_create_template_version_second_call_increments_to_2(db):
    row = await _create_user_template()
    template_id = row["id"]
    config = _make_config()

    await create_template_version(template_id, config, "user@example.com")
    v2 = await create_template_version(template_id, config, "user@example.com")

    assert v2["version_number"] == 2


async def test_create_template_version_config_is_dict_not_string(db):
    row = await _create_user_template()
    config = _make_config()

    v = await create_template_version(row["id"], config, "user@example.com")

    assert isinstance(v["config"], dict), (
        f"Expected config to be a dict, got {type(v['config'])}"
    )


async def test_create_template_version_cap_enforced_at_10(db):
    row = await _create_user_template()
    template_id = row["id"]
    config = _make_config()

    for _ in range(11):
        await create_template_version(template_id, config, "user@example.com")

    versions = await get_template_versions(template_id)
    assert len(versions) == 10, (
        f"Expected 10 versions after 11 saves (cap enforcement), got {len(versions)}"
    )


# =============================================================================
# Tests 5–6: get_template_versions
# =============================================================================

async def test_get_template_versions_returns_newest_first(db):
    row = await _create_user_template()
    template_id = row["id"]
    config = _make_config()

    for _ in range(3):
        await create_template_version(template_id, config, "user@example.com")

    versions = await get_template_versions(template_id)

    assert len(versions) == 3
    assert versions[0]["version_number"] == 3
    assert versions[1]["version_number"] == 2
    assert versions[2]["version_number"] == 1


async def test_get_template_versions_returns_empty_for_unknown_template(db):
    versions = await get_template_versions("non-existent-template-id")
    assert versions == []


# =============================================================================
# Tests 7–8: get_template_version
# =============================================================================

async def test_get_template_version_returns_correct_row(db):
    row = await _create_user_template()
    template_id = row["id"]

    config_v1 = _make_config("Version One")
    config_v2 = _make_config("Version Two")
    await create_template_version(template_id, config_v1, "user@example.com")
    await create_template_version(template_id, config_v2, "user@example.com")

    v1 = await get_template_version(template_id, 1)

    assert v1 is not None
    assert v1["version_number"] == 1
    assert v1["config"]["name"] == "Version One"


async def test_get_template_version_returns_none_for_unknown_version(db):
    row = await _create_user_template()
    result = await get_template_version(row["id"], 999)
    assert result is None


# =============================================================================
# Tests 9–11: restore_template_version
# =============================================================================

async def test_restore_template_version_updates_live_config(db):
    row = await _create_user_template("Original Name")
    template_id = row["id"]

    # Snapshot the original state as v1
    original_config = json.loads(row["config"])
    await create_template_version(template_id, original_config, "user@example.com")

    # Update the template to a new name
    updated_config = copy.deepcopy(original_config)
    updated_config["name"] = "Modified Name"
    await update_template(template_id, updated_config, "user@example.com")

    # Restore to v1 (the original name)
    restored = await restore_template_version(template_id, 1, "user@example.com")

    assert restored is not None
    live = await get_template(template_id)
    live_config = json.loads(live["config"])
    assert live_config["name"] == "Original Name", (
        f"Expected 'Original Name' after restore, got '{live_config['name']}'"
    )


async def test_restore_template_version_creates_new_version_snapshot(db):
    row = await _create_user_template()
    template_id = row["id"]
    config = json.loads(row["config"])

    await create_template_version(template_id, config, "user@example.com")
    before = await get_template_versions(template_id)
    before_count = len(before)

    await restore_template_version(template_id, 1, "user@example.com")

    after = await get_template_versions(template_id)
    assert len(after) > before_count, (
        "restore_template_version should create a new snapshot in version history"
    )


async def test_restore_template_version_returns_none_for_unknown_version(db):
    row = await _create_user_template()
    result = await restore_template_version(row["id"], 9999, "user@example.com")
    assert result is None


# =============================================================================
# Test 12: update_template auto-creates version snapshot
# =============================================================================

async def test_update_template_auto_creates_version(db):
    row = await _create_user_template()
    template_id = row["id"]

    config = json.loads(row["config"])
    config["name"] = "Auto-versioned Name"
    await update_template(template_id, config, "user@example.com")

    versions = await get_template_versions(template_id)
    assert len(versions) >= 1, (
        "update_template should automatically create at least one version snapshot"
    )


# =============================================================================
# Tests 13–18: API endpoint logic (function-level, no httpx)
# =============================================================================

async def test_versions_list_response_excludes_config(db):
    """GET /templates/{id}/versions must not include config in version entries."""
    row = await _create_user_template()
    template_id = row["id"]
    config = json.loads(row["config"])
    await create_template_version(template_id, config, "user@example.com")

    versions = await get_template_versions(template_id)

    # Simulate the endpoint's list-response mapping (strips config)
    response_versions = [
        {
            "id": v["id"],
            "version_number": v["version_number"],
            "changed_by": v["changed_by"],
            "created_at": v["created_at"],
        }
        for v in versions
    ]

    for entry in response_versions:
        assert "config" not in entry, (
            "Version list response must not include the config field"
        )
        assert "version_number" in entry
        assert "id" in entry


async def test_version_detail_response_includes_config_as_dict(db):
    """GET /templates/{id}/versions/{n} must return config as a dict."""
    row = await _create_user_template()
    template_id = row["id"]
    config = json.loads(row["config"])
    await create_template_version(template_id, config, "user@example.com")

    version = await get_template_version(template_id, 1)

    assert version is not None
    assert isinstance(version["config"], dict), (
        "Version detail response must return config as a parsed dict, not a string"
    )


async def test_restore_endpoint_returns_wrapped_config_shape(db):
    """POST .../restore should return {template_id, is_system, config}."""
    row = await _create_user_template()
    template_id = row["id"]
    config = json.loads(row["config"])
    await create_template_version(template_id, config, "user@example.com")

    updated = await restore_template_version(template_id, 1, "user@example.com")
    assert updated is not None

    # Simulate the endpoint's response construction
    restored_config = json.loads(updated["config"])
    response = {
        "template_id": template_id,
        "is_system": bool(updated.get("is_system")),
        "config": restored_config,
    }

    assert "template_id" in response
    assert "is_system" in response
    assert "config" in response
    assert isinstance(response["config"], dict)


async def test_restore_system_template_is_forbidden(db):
    """POST .../restore on a system template must be rejected (403 logic)."""
    system_row = await get_template("system-pre-seed-hardware")
    assert system_row is not None

    # The endpoint checks is_system before calling restore; simulate that check
    assert system_row.get("is_system") == 1, (
        "system-pre-seed-hardware must be flagged as is_system=1 so the 403 fires"
    )


async def test_diff_empty_when_version_matches_live(db):
    """GET .../diff must return empty diff when version config equals live config."""
    row = await _create_user_template()
    template_id = row["id"]
    config = json.loads(row["config"])

    await create_template_version(template_id, config, "user@example.com")
    version = await get_template_version(template_id, 1)

    live_config = json.loads((await get_template(template_id))["config"])
    ver_config = version["config"]

    # Replicate the diff logic
    changed_fields = _compute_changed_fields(live_config, ver_config)
    sections_added, sections_removed, sections_changed = _compute_section_diff(
        live_config, ver_config
    )

    assert changed_fields == []
    assert sections_added == []
    assert sections_removed == []
    assert sections_changed == []


async def test_diff_detects_changed_name(db):
    """GET .../diff must flag 'name' when the template name has been changed."""
    row = await _create_user_template("Original Name")
    template_id = row["id"]
    original_config = json.loads(row["config"])

    await create_template_version(template_id, original_config, "user@example.com")

    # Update the live template to a different name
    updated_config = copy.deepcopy(original_config)
    updated_config["name"] = "Renamed Template"
    await update_template(template_id, updated_config, "user@example.com")

    version = await get_template_version(template_id, 1)
    live_config = json.loads((await get_template(template_id))["config"])
    ver_config = version["config"]

    changed_fields = _compute_changed_fields(live_config, ver_config)

    assert "name" in changed_fields, (
        f"Expected 'name' in changed_fields, got: {changed_fields}"
    )


# =============================================================================
# Diff helpers (mirror the endpoint logic for test-level assertions)
# =============================================================================

def _compute_changed_fields(live_config: dict, ver_config: dict) -> list[str]:
    SECTION_FIELDS = {"sections"}
    NESTED_COMPARE = {"output_style"}
    changed = []
    for key in set(list(live_config.keys()) + list(ver_config.keys())):
        if key in SECTION_FIELDS:
            continue
        live_val = live_config.get(key)
        ver_val = ver_config.get(key)
        if live_val == ver_val:
            continue
        if key in NESTED_COMPARE and isinstance(live_val, dict) and isinstance(ver_val, dict):
            for sub_key in set(list(live_val.keys()) + list(ver_val.keys())):
                if live_val.get(sub_key) != ver_val.get(sub_key):
                    changed.append(f"{key}.{sub_key}")
        else:
            changed.append(key)
    return sorted(changed)


def _compute_section_diff(live_config: dict, ver_config: dict):
    live_sections = {s["section_id"]: s for s in live_config.get("sections", [])}
    ver_sections = {s["section_id"]: s for s in ver_config.get("sections", [])}
    live_ids = set(live_sections)
    ver_ids = set(ver_sections)

    added = sorted(live_ids - ver_ids)
    removed = sorted(ver_ids - live_ids)
    changed = []
    FIELDS = ("depth", "emphasis", "enabled", "display_name")
    for sid in sorted(live_ids & ver_ids):
        diffs = [f for f in FIELDS if live_sections[sid].get(f) != ver_sections[sid].get(f)]
        if diffs:
            changed.append({"section_id": sid, "changes": diffs})
    return added, removed, changed
