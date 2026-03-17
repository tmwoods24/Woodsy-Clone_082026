"""
Tests for web/section_registry.py — Phase 1.1
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from web.section_registry import (
    SECTION_REGISTRY,
    get_active_sections,
    get_all_sections,
    get_sections_for_focus,
    get_sections_for_context,
    get_section,
)
from specialist_prompts import SPECIALIST_PROMPTS


ACTIVE_IDS = {
    "executive_summary",
    "management_team",
    "market_opportunity",
    "business_model",
    "product_technology",
    "gtm_strategy",
    "traction_momentum",
    "competitive_landscape",
    "moat_defensibility",
    "risks_open_questions",
}

COMING_SOON_IDS = {
    "unit_economics",
    "ai_model_architecture",
    "product_led_growth",
    "saas_metrics",
    "developer_ecosystem",
}


# ── T1: All 10 current section_ids present with prompt_status == "active" ────

def test_all_active_section_ids_present():
    for sid in ACTIVE_IDS:
        assert sid in SECTION_REGISTRY, f"Missing section_id: {sid}"
        assert SECTION_REGISTRY[sid].prompt_status == "active"


# ── T2: get_active_sections() excludes all coming_soon entries ────────────────

def test_get_active_sections_excludes_coming_soon():
    active = get_active_sections()
    for sid in COMING_SOON_IDS:
        assert sid not in active, f"coming_soon section appeared in active: {sid}"


# ── T3: get_active_sections() returns exactly 10 entries ─────────────────────

def test_get_active_sections_count():
    assert len(get_active_sections()) == 10


# ── T4: All active specialist_prompt_keys match SPECIALIST_PROMPTS keys ───────

def test_active_specialist_prompt_keys_match():
    active = get_active_sections()
    registry_keys = {v.specialist_prompt_key for v in active.values()}
    prompt_keys = set(SPECIALIST_PROMPTS.keys())
    assert registry_keys == prompt_keys, (
        f"Mismatch.\nRegistry keys: {registry_keys}\nPrompt keys: {prompt_keys}"
    )


# ── T5: get_sections_for_focus("hardware") returns all 10 active sections ─────

def test_get_sections_for_focus_hardware():
    result = get_sections_for_focus("hardware")
    assert len(result) == 10
    assert set(result.keys()) == ACTIVE_IDS


# ── T6: get_sections_for_focus("ai-ml") returns 10 active sections ────────────
#    coming_soon entries excluded even when focus matches

def test_get_sections_for_focus_ai_ml_excludes_coming_soon():
    result = get_sections_for_focus("ai-ml")
    assert len(result) == 10
    for sid in COMING_SOON_IDS:
        assert sid not in result


# ── T7: get_section("management_team") returns the correct entry ──────────────

def test_get_section_returns_correct_entry():
    entry = get_section("management_team")
    assert entry is not None
    assert entry.section_id == "management_team"
    assert entry.canonical_name == "Management Team"
    assert entry.category == "universal"


# ── T8: get_section("nonexistent_id") returns None ───────────────────────────

def test_get_section_nonexistent_returns_none():
    assert get_section("nonexistent_id") is None


# ── T9: No two entries share the same canonical_name ─────────────────────────

def test_canonical_names_are_unique():
    names = [v.canonical_name for v in SECTION_REGISTRY.values()]
    assert len(names) == len(set(names)), "Duplicate canonical_name found in SECTION_REGISTRY"


# ── T10: No two entries share the same section_id ────────────────────────────

def test_section_ids_are_unique():
    ids = list(SECTION_REGISTRY.keys())
    assert len(ids) == len(set(ids)), "Duplicate section_id found in SECTION_REGISTRY"


# ── Bonus: get_sections_for_context respects both focus and stage ─────────────

def test_get_sections_for_context_novel_vertical():
    """A novel vertical like 'fintech' should return all 'all'-tagged active sections."""
    result = get_sections_for_context(focus="fintech", stage="pre-seed")
    assert len(result) == 10
    assert set(result.keys()) == ACTIVE_IDS


def test_get_sections_for_context_novel_stage():
    """A novel stage should return all 'all'-tagged active sections."""
    result = get_sections_for_context(focus="hardware", stage="growth")
    assert len(result) == 10


def test_applicable_stages_field_exists():
    """All 15 registry entries have applicable_stages defined."""
    for sid, defn in SECTION_REGISTRY.items():
        assert hasattr(defn, "applicable_stages"), f"Missing applicable_stages on {sid}"
        assert defn.applicable_stages is not None
