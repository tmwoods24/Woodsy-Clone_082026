"""
Tests for web/template_schema.py — Phase 1.2
"""

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from pydantic import ValidationError

from web.template_schema import (
    CustomField,
    FrameworkConfig,
    FrameworkDimension,
    GuidedRouteTags,
    OutputStyleConfig,
    SectionConfig,
    TemplateConfig,
)


# =============================================================================
# Helpers
# =============================================================================

def make_section(section_id: str, order: int, **kwargs) -> dict:
    return {"section_id": section_id, "order": order, **kwargs}


def minimal_template(**kwargs) -> TemplateConfig:
    """A valid 10-section template with no framework."""
    sections = [
        make_section("executive_summary", 1),
        make_section("management_team", 2),
        make_section("market_opportunity", 3),
        make_section("business_model", 4),
        make_section("product_technology", 5),
        make_section("gtm_strategy", 6),
        make_section("traction_momentum", 7),
        make_section("competitive_landscape", 8),
        make_section("moat_defensibility", 9),
        make_section("risks_open_questions", 10),
    ]
    return TemplateConfig(name="Test Template", sections=sections, **kwargs)


def five_ms_framework(section_ids: list[str]) -> FrameworkConfig:
    """Returns a valid 5-dimension framework using sections from the given list."""
    return FrameworkConfig(
        name="5 M's",
        dimensions=[
            FrameworkDimension(display_name="Management", description="Team assessment.", source_sections=["management_team"], order=1),
            FrameworkDimension(display_name="Market", description="Market opportunity.", source_sections=["market_opportunity"], order=2),
            FrameworkDimension(display_name="Model", description="Business model.", source_sections=["business_model"], order=3),
            FrameworkDimension(display_name="Momentum", description="Traction.", source_sections=["traction_momentum"], order=4),
            FrameworkDimension(display_name="Moat", description="Defensibility.", source_sections=["moat_defensibility"], order=5),
        ],
    )


# =============================================================================
# Tests 1–3: create_default
# =============================================================================

def test_create_default_hardware_preseed_has_10_sections():
    t = TemplateConfig.create_default("pre-seed", "hardware")
    assert len(t.sections) == 10


def test_create_default_software_seed_returns_active_sections():
    t = TemplateConfig.create_default("seed", "software")
    # software focus: 10 universal + 4 focus-specific active sections
    # (unit_economics, product_led_growth, saas_metrics, developer_ecosystem)
    # + 3 __saas variants = 17 total
    assert len(t.sections) == 17
    for s in t.sections:
        assert s.prompt_status == "active"


def test_create_default_framework_is_none():
    t = TemplateConfig.create_default("pre-seed", "hardware")
    assert t.framework is None


# =============================================================================
# Tests 4–6: TemplateConfig cross-field validators
# =============================================================================

def test_disabling_all_sections_raises():
    sections = [make_section("executive_summary", 1, enabled=False)]
    with pytest.raises(ValidationError, match="at least one enabled section"):
        TemplateConfig(name="Test", sections=sections)


def test_duplicate_order_raises():
    sections = [
        make_section("executive_summary", 1),
        make_section("management_team", 1),   # duplicate order
    ]
    with pytest.raises(ValidationError, match="Duplicate order value"):
        TemplateConfig(name="Test", sections=sections)


def test_duplicate_section_ids_raises():
    sections = [
        make_section("executive_summary", 1),
        make_section("executive_summary", 2),  # duplicate section_id
    ]
    with pytest.raises(ValidationError, match="Duplicate section_id"):
        TemplateConfig(name="Test", sections=sections)


# =============================================================================
# Tests 7–8: Framework cross-section validation
# =============================================================================

def test_framework_dimension_referencing_missing_section_raises():
    sections = [make_section("executive_summary", 1)]
    framework = FrameworkConfig(
        name="Test",
        dimensions=[
            FrameworkDimension(display_name="A", description="Desc.", source_sections=["management_team"], order=1),
            FrameworkDimension(display_name="B", description="Desc.", source_sections=["market_opportunity"], order=2),
            FrameworkDimension(display_name="C", description="Desc.", source_sections=["executive_summary"], order=3),
        ],
    )
    with pytest.raises(ValidationError, match="does not exist in this template"):
        TemplateConfig(name="Test", sections=sections, framework=framework)


def test_framework_none_no_validation_error():
    t = minimal_template(framework=None)
    assert t.framework is None


# =============================================================================
# Tests 9–13: SectionConfig validators
# =============================================================================

def test_emphasis_over_500_chars_raises():
    with pytest.raises(ValidationError, match="500 chars"):
        SectionConfig(section_id="executive_summary", order=1, emphasis="x" * 501)


def test_more_than_3_custom_fields_raises():
    fields = [
        CustomField(display_name=f"Field {i}", description="desc", field_type="text", target_section="executive_summary")
        for i in range(4)
    ]
    with pytest.raises(ValidationError, match="Maximum is 3"):
        SectionConfig(section_id="executive_summary", order=1, custom_fields=fields)


def test_empty_string_emphasis_coerces_to_none():
    s = SectionConfig(section_id="executive_summary", order=1, emphasis="")
    assert s.emphasis is None


def test_section_config_auto_populates_from_registry():
    s = SectionConfig(section_id="management_team", order=1)
    assert s.specialist_prompt_key == "Management Team"
    assert s.schema_class == "ManagementTeam"
    assert s.prompt_status == "active"


def test_unregistered_section_id_raises():
    with pytest.raises(ValidationError, match="is not registered"):
        SectionConfig(section_id="not_a_real_section", order=1)


# =============================================================================
# Tests 14–16: FrameworkConfig validators
# =============================================================================

def _make_dims(n: int) -> list[FrameworkDimension]:
    return [
        FrameworkDimension(
            display_name=f"Dim {i}",
            description="Description.",
            source_sections=["executive_summary"],
            order=i,
        )
        for i in range(1, n + 1)
    ]


def test_framework_with_2_dimensions_raises():
    with pytest.raises(ValidationError, match="between 3 and 7"):
        FrameworkConfig(name="Test", dimensions=_make_dims(2))


def test_framework_with_8_dimensions_raises():
    with pytest.raises(ValidationError, match="between 3 and 7"):
        FrameworkConfig(name="Test", dimensions=_make_dims(8))


def test_framework_duplicate_display_names_raises():
    dims = [
        FrameworkDimension(display_name="Same", description="Desc.", source_sections=["executive_summary"], order=1),
        FrameworkDimension(display_name="Same", description="Desc.", source_sections=["management_team"], order=2),
        FrameworkDimension(display_name="Other", description="Desc.", source_sections=["market_opportunity"], order=3),
    ]
    with pytest.raises(ValidationError, match="Duplicate found"):
        FrameworkConfig(name="Test", dimensions=dims)


# =============================================================================
# Tests 17–18: Section filtering methods
# =============================================================================

def test_get_enabled_sections_returns_enabled_sorted():
    t = minimal_template()
    # Disable a middle section
    t.sections[4].enabled = False
    enabled = t.get_enabled_sections()
    assert all(s.enabled for s in enabled)
    assert len(enabled) == 9
    orders = [s.order for s in enabled]
    assert orders == sorted(orders)


def test_get_runnable_sections_excludes_disabled():
    # unit_economics is now active; disabled sections are excluded regardless of status
    sections = [
        make_section("executive_summary", 1),
        make_section("unit_economics", 2, enabled=False),
    ]
    t = TemplateConfig(name="Test", sections=sections)
    runnable = t.get_runnable_sections()
    runnable_ids = {s.section_id for s in runnable}
    assert "executive_summary" in runnable_ids
    assert "unit_economics" not in runnable_ids


# =============================================================================
# Tests 19–20: estimate_token_cost
# =============================================================================

def test_estimate_token_cost_deep_dive_greater_than_snapshot():
    deep = minimal_template()
    for s in deep.sections:
        s.depth = "deep_dive"

    snap = minimal_template()
    for s in snap.sections:
        s.depth = "snapshot"

    assert deep.estimate_token_cost()["total"] > snap.estimate_token_cost()["total"]


def test_estimate_token_cost_excludes_disabled():
    # unit_economics is now active; disabled sections are excluded from cost estimate
    sections = [
        make_section("executive_summary", 1),
        make_section("unit_economics", 2, enabled=False),
    ]
    t = TemplateConfig(name="Test", sections=sections)
    cost = t.estimate_token_cost()
    assert "unit_economics" not in cost["per_section"]
    assert "executive_summary" in cost["per_section"]


# =============================================================================
# Test 21: to_versioned_dict
# =============================================================================

def test_to_versioned_dict_includes_schema_version():
    t = minimal_template()
    d = t.to_versioned_dict()
    assert "schema_version" in d
    assert d["schema_version"] == "1.0.0"
    # schema_version should be the first key
    assert list(d.keys())[0] == "schema_version"


# =============================================================================
# Test 22: Round-trip
# =============================================================================

def test_round_trip_equality():
    t1 = minimal_template(framework=five_ms_framework([
        "management_team", "market_opportunity", "business_model",
        "traction_momentum", "moat_defensibility",
    ]))
    data = t1.to_versioned_dict()
    t2 = TemplateConfig(**data)
    assert t1 == t2


# =============================================================================
# Test 23: mhub_template.json
# =============================================================================

def test_mhub_template_json_loads_and_validates():
    json_path = os.path.join(
        os.path.dirname(__file__), "..", "data", "templates", "mhub_template.json"
    )
    with open(json_path, "r") as f:
        data = json.load(f)

    t = TemplateConfig(**data)

    assert len(t.sections) == 10
    assert t.framework is not None
    assert len(t.framework.dimensions) == 5
    assert t.schema_version == "1.0.0"

# =============================================================================
# Tests 24–26: OutputStyleConfig.target_length
# =============================================================================

def test_output_style_config_default_target_length_is_standard():
    s = OutputStyleConfig()
    assert s.target_length == "standard"


def test_output_style_config_accepts_concise_and_comprehensive():
    s1 = OutputStyleConfig(target_length="concise")
    assert s1.target_length == "concise"
    s2 = OutputStyleConfig(target_length="comprehensive")
    assert s2.target_length == "comprehensive"


def test_output_style_config_rejects_invalid_target_length():
    with pytest.raises(ValidationError):
        OutputStyleConfig(target_length="verbose")
