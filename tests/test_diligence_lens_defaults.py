"""
Tests for web/diligence_lens_defaults.py

Tests cover:
  - get_focus_categories()
  - get_subverticals()
  - get_lenses()
  - merge_emphasis() — base, stage profile, override, and truncation
"""

import os
import sys

import pytest

os.environ.setdefault("OPENAI_API_KEY", "test-placeholder")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from web.diligence_lens_defaults import (
    get_focus_categories,
    get_subverticals,
    get_lenses,
    merge_emphasis,
    _truncate_emphasis,
)


# =============================================================================
# get_focus_categories()
# =============================================================================

def test_get_focus_categories_returns_16_strings():
    result = get_focus_categories()
    assert isinstance(result, list)
    assert len(result) == 16
    for item in result:
        assert isinstance(item, str)
        assert len(item) > 0


# =============================================================================
# get_subverticals()
# =============================================================================

def test_get_subverticals_technology_infrastructure_non_empty():
    result = get_subverticals("technology_infrastructure")
    assert isinstance(result, list)
    assert len(result) > 0
    for item in result:
        assert "vertical_id" in item
        assert "vertical_label" in item


def test_get_subverticals_other_returns_empty():
    result = get_subverticals("other")
    assert result == []


def test_get_subverticals_unknown_returns_empty():
    result = get_subverticals("unknown_focus_xyz")
    assert result == []


# =============================================================================
# get_lenses()
# =============================================================================

def test_get_lenses_known_combo_returns_non_empty():
    result = get_lenses("technology_infrastructure", "saas")
    assert isinstance(result, list)
    assert len(result) > 0
    for lens in result:
        assert "lens_id" in lens
        assert "label" in lens
        assert "description" in lens
        assert "section_emphasis" in lens


def test_get_lenses_unknown_combo_returns_empty():
    result = get_lenses("unknown_focus", "unknown_vertical")
    assert result == []


# =============================================================================
# merge_emphasis()
# =============================================================================

def test_merge_emphasis_known_inputs_returns_dict_with_section_keys():
    result = merge_emphasis(
        focus_id="technology_infrastructure",
        vertical_id="saas",
        lens_ids=["net_retention_expansion"],
        stage="seed",
    )
    assert isinstance(result, dict)
    assert len(result) > 0
    for key in result:
        assert isinstance(key, str)
        assert isinstance(result[key], str)


def test_merge_emphasis_unknown_focus_vertical_returns_empty():
    result = merge_emphasis(
        focus_id="unknown_focus",
        vertical_id="unknown_vertical",
        lens_ids=["some_lens"],
        stage="seed",
    )
    assert result == {}


def test_merge_emphasis_no_lens_ids_returns_empty():
    result = merge_emphasis(
        focus_id="technology_infrastructure",
        vertical_id="saas",
        lens_ids=[],
        stage="seed",
    )
    assert result == {}


def test_merge_emphasis_values_do_not_exceed_500_chars():
    result = merge_emphasis(
        focus_id="technology_infrastructure",
        vertical_id="saas",
        lens_ids=["net_retention_expansion", "enterprise_sales_efficiency"],
        stage="seed",
    )
    assert isinstance(result, dict)
    for section_id, text in result.items():
        assert len(text) <= 500, (
            f"Section '{section_id}' emphasis exceeds 500 chars: {len(text)}"
        )


def test_merge_emphasis_stage_profile_appended_when_no_override():
    """Both base lens text and stage profile text should appear in result."""
    result = merge_emphasis(
        focus_id="technology_infrastructure",
        vertical_id="saas",
        lens_ids=["net_retention_expansion"],
        stage="seed",
    )
    # net_retention_expansion has emphasis for traction_momentum
    assert "traction_momentum" in result
    text = result["traction_momentum"]

    # Base lens text should start the combined string
    assert "expansion" in text.lower() or "retention" in text.lower() or "growth" in text.lower()

    # Stage profile for seed + traction_momentum contains this phrase
    from web.stage_profiles import STAGE_PROFILES
    stage_profile_text = STAGE_PROFILES["seed"]["traction_momentum"]
    # At least the first sentence of the stage profile should appear
    first_sentence_fragment = "At seed"
    assert first_sentence_fragment in text, (
        f"Stage profile addendum not found in merged text.\n"
        f"Expected '{first_sentence_fragment}' in:\n{text}"
    )


def test_merge_emphasis_override_fires_for_known_4_tuple():
    """Stage lens override should fully replace base for the matching 4-tuple."""
    from web.stage_lens_overrides import STAGE_LENS_OVERRIDES

    result = merge_emphasis(
        focus_id="healthcare_biotech",
        vertical_id="medical_devices",
        lens_ids=["regulatory_clearance"],
        stage="series-a",
    )
    assert isinstance(result, dict)
    assert len(result) > 0

    # Verify the override dict exists for this 4-tuple
    override = STAGE_LENS_OVERRIDES.get(
        ("healthcare_biotech", "medical_devices", "regulatory_clearance", "series-a")
    )
    assert override is not None

    # All sections in the override should appear in the result
    for section_id in override:
        assert section_id in result


def test_merge_emphasis_override_result_does_not_contain_stage_profile_text():
    """
    Override fully replaces — each section in the result must exactly equal the
    truncated override text, confirming the stage profile addendum was NOT appended.
    """
    from web.stage_profiles import STAGE_PROFILES
    from web.stage_lens_overrides import STAGE_LENS_OVERRIDES
    from web.diligence_lens_defaults import _truncate_emphasis

    result = merge_emphasis(
        focus_id="healthcare_biotech",
        vertical_id="medical_devices",
        lens_ids=["regulatory_clearance"],
        stage="series-a",
    )
    assert isinstance(result, dict)
    assert len(result) > 0

    override = STAGE_LENS_OVERRIDES[
        ("healthcare_biotech", "medical_devices", "regulatory_clearance", "series-a")
    ]

    for section_id in override:
        assert section_id in result, f"Expected section '{section_id}' in result"
        expected = _truncate_emphasis(override[section_id])
        assert result[section_id] == expected, (
            f"Section '{section_id}' result does not exactly match the override text — "
            f"stage profile may have been incorrectly appended.\n"
            f"Expected:\n{expected}\nGot:\n{result[section_id]}"
        )
        # Confirm the stage profile addendum does not appear verbatim as an
        # extension of the result (would be detectable when the addendum starts
        # with text not present in the override).
        stage_addendum = STAGE_PROFILES.get("series-a", {}).get(section_id, "")
        if stage_addendum and len(override[section_id]) < 490:
            # Only check when override is short enough that any appended addendum
            # wouldn't be fully swallowed by truncation at the override boundary.
            assert result[section_id] == expected, (
                f"Section '{section_id}' result contains more text than the override alone."
            )
