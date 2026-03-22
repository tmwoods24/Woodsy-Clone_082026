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


UNIVERSAL_IDS = {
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

# Sections active for software focus (universal + software-applicable + __saas variants)
SOFTWARE_IDS = UNIVERSAL_IDS | {
    "unit_economics",
    "product_led_growth",
    "saas_metrics",
    "developer_ecosystem",
    "product_technology__saas",
    "business_model__saas",
    "gtm_strategy__saas",
}

# Sections active for ai-ml focus (universal + ai-ml-applicable + __ai variants)
AI_ML_IDS = UNIVERSAL_IDS | {
    "unit_economics",
    "ai_model_architecture",
    "product_led_growth",
    "saas_metrics",
    "developer_ecosystem",
    "product_technology__ai",
    "business_model__ai",
    "gtm_strategy__ai",
}


# ── T1: All 10 universal section_ids present with prompt_status == "active" ───

def test_all_universal_section_ids_present():
    for sid in UNIVERSAL_IDS:
        assert sid in SECTION_REGISTRY, f"Missing section_id: {sid}"
        assert SECTION_REGISTRY[sid].prompt_status == "active"


# ── T2: Formerly coming_soon sections are now active ─────────────────────────

def test_formerly_coming_soon_sections_are_now_active():
    active = get_active_sections()
    for sid in {"unit_economics", "ai_model_architecture", "product_led_growth",
                "saas_metrics", "developer_ecosystem"}:
        assert sid in active, f"Expected {sid} to be active"
        assert active[sid].prompt_status == "active"


# ── T3: get_active_sections() returns 21 entries ─────────────────────────────
#    10 universal + 5 formerly coming_soon + 6 focus-specific variants

def test_get_active_sections_count():
    assert len(get_active_sections()) == 21


# ── T4: All active specialist_prompt_keys match SPECIALIST_PROMPTS keys ───────

def test_active_specialist_prompt_keys_match():
    active = get_active_sections()
    registry_keys = {v.specialist_prompt_key for v in active.values()}
    prompt_keys = set(SPECIALIST_PROMPTS.keys())
    assert registry_keys == prompt_keys, (
        f"Mismatch.\nRegistry keys: {registry_keys}\nPrompt keys: {prompt_keys}"
    )


# ── T5: get_sections_for_focus("hardware") returns the 10 universal sections ──

def test_get_sections_for_focus_hardware():
    result = get_sections_for_focus("hardware")
    assert len(result) == 10
    assert set(result.keys()) == UNIVERSAL_IDS


# ── T6: get_sections_for_focus("ai-ml") returns 18 sections ──────────────────
#    10 universal + 5 ai-ml-applicable + 3 __ai variants

def test_get_sections_for_focus_ai_ml():
    result = get_sections_for_focus("ai-ml")
    assert len(result) == 18
    assert set(result.keys()) == AI_ML_IDS
    # software-only variants must not appear
    for sid in {"product_technology__saas", "business_model__saas", "gtm_strategy__saas"}:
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


# ── T9: Universal sections have unique canonical names ───────────────────────
#    Focus-specific variants intentionally share canonical_names with their base
#    sections (e.g., "Product & Technology" for both product_technology and
#    product_technology__saas). Uniqueness is only enforced among universal sections.

def test_universal_sections_have_unique_canonical_names():
    universal = {k: v for k, v in SECTION_REGISTRY.items()
                 if v.applicable_focuses == "all"}
    names = [v.canonical_name for v in universal.values()]
    assert len(names) == len(set(names)), (
        "Duplicate canonical_name found among universal sections"
    )


# ── T10: No two entries share the same section_id ────────────────────────────

def test_section_ids_are_unique():
    ids = list(SECTION_REGISTRY.keys())
    assert len(ids) == len(set(ids)), "Duplicate section_id found in SECTION_REGISTRY"


# ── Bonus: get_sections_for_context respects both focus and stage ─────────────

def test_get_sections_for_context_novel_vertical():
    """A novel vertical like 'fintech' should return all 'all'-tagged active sections."""
    result = get_sections_for_context(focus="fintech", stage="pre-seed")
    assert len(result) == 10
    assert set(result.keys()) == UNIVERSAL_IDS


def test_get_sections_for_context_novel_stage():
    """A novel stage should return all 'all'-tagged active sections."""
    result = get_sections_for_context(focus="hardware", stage="growth")
    assert len(result) == 10


def test_applicable_stages_field_exists():
    """All 15 registry entries have applicable_stages defined."""
    for sid, defn in SECTION_REGISTRY.items():
        assert hasattr(defn, "applicable_stages"), f"Missing applicable_stages on {sid}"
        assert defn.applicable_stages is not None
