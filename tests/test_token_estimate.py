"""
Tests for Phase 2.2 — estimate_token_cost() extension.

Tests 1–12 as specified, including regression copies of the two
Phase 1 tests (11–12) to confirm the extension did not break them.
"""

import os
import sys

import pytest

os.environ.setdefault("OPENAI_API_KEY", "test-placeholder")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from web.template_schema import SectionConfig, TemplateConfig


# =============================================================================
# Helpers
# =============================================================================

def make_section(section_id: str, order: int, depth: str = "standard",
                 output_length: str = "standard", enabled: bool = True) -> SectionConfig:
    return SectionConfig(
        section_id=section_id,
        order=order,
        depth=depth,
        output_length=output_length,
        enabled=enabled,
    )


def single_section_template(depth: str = "standard",
                             output_length: str = "standard") -> TemplateConfig:
    return TemplateConfig(
        name="Test",
        sections=[make_section("management_team", 1, depth=depth, output_length=output_length)],
    )


def minimal_template() -> TemplateConfig:
    """10-section template — mirrors Phase 1 test helper."""
    from web.section_registry import get_active_sections
    ids = list(get_active_sections().keys())
    return TemplateConfig(
        name="Minimal",
        sections=[SectionConfig(section_id=sid, order=i + 1) for i, sid in enumerate(ids)],
    )


# =============================================================================
# Tests 1–3: output_length effect on output tokens and input tokens
# =============================================================================

def test_brief_produces_lower_output_than_standard():
    brief = single_section_template(output_length="brief")
    std = single_section_template(output_length="standard")
    brief_out = brief.estimate_token_cost()["per_section"]["management_team"]["output"]
    std_out = std.estimate_token_cost()["per_section"]["management_team"]["output"]
    assert brief_out < std_out


def test_extended_produces_higher_output_than_standard():
    ext = single_section_template(output_length="extended")
    std = single_section_template(output_length="standard")
    ext_out = ext.estimate_token_cost()["per_section"]["management_team"]["output"]
    std_out = std.estimate_token_cost()["per_section"]["management_team"]["output"]
    assert ext_out > std_out


def test_output_length_does_not_affect_input_tokens():
    brief = single_section_template(output_length="brief")
    ext = single_section_template(output_length="extended")
    brief_in = brief.estimate_token_cost()["per_section"]["management_team"]["input"]
    ext_in = ext.estimate_token_cost()["per_section"]["management_team"]["input"]
    assert brief_in == ext_in


# =============================================================================
# Tests 4–5: concrete calculation checks
# =============================================================================

def test_standard_depth_standard_length_output_is_800():
    result = single_section_template(depth="standard", output_length="standard")
    out = result.estimate_token_cost()["per_section"]["management_team"]["output"]
    assert out == int(800 * 1.0 * 1.0)  # 800


def test_deep_dive_extended_output_is_1920():
    result = single_section_template(depth="deep_dive", output_length="extended")
    out = result.estimate_token_cost()["per_section"]["management_team"]["output"]
    assert out == int(800 * 1.6 * 1.5)  # 1920


# =============================================================================
# Tests 6–8: cost fields
# =============================================================================

def test_estimated_cost_usd_is_present_and_positive():
    result = single_section_template().estimate_token_cost()
    assert "estimated_cost_usd" in result
    assert result["estimated_cost_usd"] > 0.0


def test_per_section_entries_each_have_positive_cost_usd():
    t = minimal_template()
    result = t.estimate_token_cost()
    for sid, entry in result["per_section"].items():
        assert "cost_usd" in entry, f"Missing cost_usd for {sid}"
        assert entry["cost_usd"] > 0.0, f"cost_usd not positive for {sid}"


def test_estimated_cost_equals_sum_of_per_section_costs():
    t = minimal_template()
    result = t.estimate_token_cost()
    per_section_sum = sum(v["cost_usd"] for v in result["per_section"].values())
    assert abs(result["estimated_cost_usd"] - per_section_sum) < 1e-9


# =============================================================================
# Test 9: zero runnable sections
# =============================================================================

def test_disabled_sections_excluded_from_cost():
    # unit_economics is now active; disabled sections are excluded from cost estimate
    # validator passes (unit_economics enabled=True), management_team disabled
    sections = [
        make_section("unit_economics", 1, enabled=True),
        make_section("management_team", 2, enabled=False),
    ]
    t = TemplateConfig(name="Test", sections=sections)
    result = t.estimate_token_cost()
    assert "unit_economics" in result["per_section"]
    assert "management_team" not in result["per_section"]


# =============================================================================
# Tests 10–11: model key behaviour
# =============================================================================

def test_model_key_matches_passed_model():
    t = single_section_template()
    result = t.estimate_token_cost(model="claude-opus-4-6")
    assert result["model"] == "claude-opus-4-6"


def test_model_key_defaults_to_sonnet():
    t = single_section_template()
    result = t.estimate_token_cost()
    assert result["model"] == "claude-sonnet-4-5-20250929"


# =============================================================================
# Tests 12a–12b: Phase 1 regression copies (verbatim test bodies)
# =============================================================================

def test_estimate_token_cost_deep_dive_greater_than_snapshot_regression():
    deep = minimal_template()
    for s in deep.sections:
        s.depth = "deep_dive"

    snap = minimal_template()
    for s in snap.sections:
        s.depth = "snapshot"

    assert deep.estimate_token_cost()["total"] > snap.estimate_token_cost()["total"]


def test_estimate_token_cost_includes_newly_active_unit_economics():
    # unit_economics is now active; both sections appear in the cost estimate
    sections = [
        make_section("executive_summary", 1),
        make_section("unit_economics", 2, enabled=True),
    ]
    t = TemplateConfig(name="Test", sections=sections)
    cost = t.estimate_token_cost()
    assert "unit_economics" in cost["per_section"]
    assert "executive_summary" in cost["per_section"]
