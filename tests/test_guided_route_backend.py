"""
Tests for Phase 2.1 — guided route backend.

Tests 1–5:   web/vertical_defaults.py (pure function tests, no DB)
Tests 6–13:  API endpoint logic (tested at function level without httpx,
             consistent with Phase 1.3 pattern)

DB tests use the same monkeypatch fixture as Phase 1.3.
"""

import json
import os
import sys

import pytest
import pytest_asyncio

os.environ.setdefault("OPENAI_API_KEY", "test-placeholder")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import web.database as db_module
from web.database import init_db
from web.vertical_defaults import (
    VERTICAL_EMPHASIS_DEFAULTS,
    VERTICAL_NAMES,
    get_vertical_defaults,
)
from web.section_registry import get_active_sections, get_all_sections

pytestmark = pytest.mark.asyncio


# =============================================================================
# Fixture — temp DB (same pattern as Phase 1.3)
# =============================================================================

@pytest_asyncio.fixture
async def db(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"
    monkeypatch.setattr(db_module, "DB_PATH", db_path)
    await init_db()
    yield db_path


@pytest_asyncio.fixture
async def empty_db(tmp_path, monkeypatch):
    """DB with the schema but no system templates seeded (simulates empty state)."""
    db_path = tmp_path / "empty.db"
    monkeypatch.setattr(db_module, "DB_PATH", db_path)
    # Create only the table structure without seeding
    import aiosqlite
    async with aiosqlite.connect(str(db_path)) as conn:
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS templates (
                id             TEXT PRIMARY KEY,
                user_email     TEXT,
                org_id         TEXT,
                name           TEXT NOT NULL,
                config         TEXT NOT NULL,
                is_default     INTEGER DEFAULT 0,
                is_system      INTEGER DEFAULT 0,
                schema_version TEXT NOT NULL DEFAULT '1.0.0',
                created_at     TEXT DEFAULT (datetime('now')),
                updated_at     TEXT DEFAULT (datetime('now'))
            )
        """)
        await conn.commit()
    yield db_path


# =============================================================================
# Tests 1–5: vertical_defaults.py
# =============================================================================

async def test_vertical_emphasis_defaults_has_exactly_11_keys():
    assert len(VERTICAL_EMPHASIS_DEFAULTS) == 11


async def test_get_vertical_defaults_other_returns_empty_dict():
    result = get_vertical_defaults("Other")
    assert result == {}


async def test_get_vertical_defaults_unknown_vertical_returns_empty_dict():
    result = get_vertical_defaults("UnknownVertical")
    assert result == {}


async def test_get_vertical_defaults_defense_govtech_has_valid_active_section_ids():
    active_ids = set(get_active_sections().keys())
    result = get_vertical_defaults("Defense/GovTech")
    assert len(result) > 0
    for section_id in result.keys():
        assert section_id in active_ids, (
            f"Defense/GovTech uses section_id '{section_id}' "
            f"which is not in the active registry"
        )


async def test_all_vertical_section_ids_are_valid_active_ids():
    active_ids = set(get_active_sections().keys())
    for vertical, emphasis_map in VERTICAL_EMPHASIS_DEFAULTS.items():
        for section_id in emphasis_map.keys():
            assert section_id in active_ids, (
                f"Vertical '{vertical}' uses section_id '{section_id}' "
                f"which is not in the active registry"
            )


# =============================================================================
# Tests 6–7: GET /api/templates/system-options
# (tested at DB-query-and-parsing level, no httpx required)
# =============================================================================

async def test_system_options_seeded_db_returns_expected_stages_and_focuses(db):
    """Seeded DB has 9 system templates spanning 3 stages × 3 focuses."""
    import aiosqlite
    async with aiosqlite.connect(str(db)) as conn:
        conn.row_factory = aiosqlite.Row
        async with conn.execute(
            "SELECT id FROM templates WHERE is_system = 1"
        ) as cursor:
            rows = await cursor.fetchall()

    stages, focuses = set(), set()
    for row in rows:
        tid = row["id"]
        if not tid.startswith("system-"):
            continue
        rest = tid[len("system-"):]
        parts = rest.rsplit("-", 1)
        if len(parts) != 2:
            continue
        stages.add(parts[0])
        focuses.add(parts[1])

    assert "pre-seed" in stages
    assert "seed" in stages
    assert "series-a" in stages
    assert "hardware" in focuses
    assert "software" in focuses
    assert "ai" in focuses


async def test_system_options_empty_db_returns_empty_lists(empty_db):
    """No system templates → parsing loop produces no output, never errors."""
    import aiosqlite
    async with aiosqlite.connect(str(empty_db)) as conn:
        conn.row_factory = aiosqlite.Row
        async with conn.execute(
            "SELECT id FROM templates WHERE is_system = 1"
        ) as cursor:
            rows = await cursor.fetchall()

    stages, focuses = set(), set()
    for row in rows:
        tid = row["id"]
        if not tid.startswith("system-"):
            continue
        rest = tid[len("system-"):]
        parts = rest.rsplit("-", 1)
        if len(parts) != 2:
            continue
        stages.add(parts[0])
        focuses.add(parts[1])

    assert sorted(stages) == []
    assert sorted(focuses) == []


# =============================================================================
# Tests 8–10: GET /api/templates/vertical-defaults
# (pure function-level tests — no HTTP transport needed)
# =============================================================================

async def test_vertical_defaults_no_param_returns_all_11_verticals():
    """Simulates the no-param branch: returns full VERTICAL_EMPHASIS_DEFAULTS dict."""
    response_body = {"verticals": VERTICAL_EMPHASIS_DEFAULTS}
    assert len(response_body["verticals"]) == 11
    assert "ClimateTech" in response_body["verticals"]
    assert "Other" in response_body["verticals"]


async def test_vertical_defaults_with_param_returns_single_vertical_shape():
    """Simulates the ?vertical=ClimateTech branch."""
    vertical = "ClimateTech"
    response_body = {
        "vertical": vertical,
        "emphasis_defaults": get_vertical_defaults(vertical),
    }
    assert response_body["vertical"] == "ClimateTech"
    assert isinstance(response_body["emphasis_defaults"], dict)
    assert len(response_body["emphasis_defaults"]) > 0


async def test_vertical_defaults_unknown_vertical_returns_empty_emphasis():
    """Unknown vertical → {"vertical": ..., "emphasis_defaults": {}} — never 404."""
    vertical = "NotAVertical"
    response_body = {
        "vertical": vertical,
        "emphasis_defaults": get_vertical_defaults(vertical),
    }
    assert response_body["vertical"] == "NotAVertical"
    assert response_body["emphasis_defaults"] == {}


# =============================================================================
# Tests 11–13: GET /api/sections/coming-soon
# (pure registry-level tests — no HTTP transport needed)
# =============================================================================

def _get_coming_soon(focus: str = "") -> list:
    """Replicates the endpoint logic for direct testing."""
    all_sections = get_all_sections()
    results = []
    for section_id, defn in all_sections.items():
        if defn.prompt_status != "coming_soon":
            continue
        if focus:
            if defn.applicable_focuses != "all" and focus not in defn.applicable_focuses:
                continue
        results.append({
            "section_id": defn.section_id,
            "canonical_name": defn.canonical_name,
            "applicable_focuses": defn.applicable_focuses,
            "category": defn.category,
        })
    return results


async def test_coming_soon_no_param_returns_all_5_sections():
    results = _get_coming_soon()
    assert len(results) == 5
    section_ids = {r["section_id"] for r in results}
    assert "unit_economics" in section_ids
    assert "ai_model_architecture" in section_ids
    assert "product_led_growth" in section_ids
    assert "saas_metrics" in section_ids
    assert "developer_ecosystem" in section_ids


async def test_coming_soon_focus_software_returns_only_software_applicable():
    results = _get_coming_soon(focus="software")
    for r in results:
        af = r["applicable_focuses"]
        assert af == "all" or "software" in af, (
            f"Section {r['section_id']} returned for focus=software "
            f"but applicable_focuses={af}"
        )
    # ai_model_architecture only has ["ai-ml"] so should be excluded
    ids = {r["section_id"] for r in results}
    assert "ai_model_architecture" not in ids


async def test_coming_soon_focus_hardware_returns_empty():
    results = _get_coming_soon(focus="hardware")
    assert results == []
