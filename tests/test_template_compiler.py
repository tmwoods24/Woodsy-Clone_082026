"""
Tests for Phase 1.4 — template_compiler.py

All 29 tests as specified. Async tests use pytest-asyncio.
LLM calls are mocked via sys.modules injection so no network access is required
and the anthropic package does not need to be installed.
"""

import os
import sys
import unittest.mock as mock

import pytest
import pytest_asyncio

# Must set OPENAI_API_KEY before importing template_compiler, because rag_config.py
# creates DEFAULT_RAG_CONFIG = RAGConfig() at module level, which fails without it.
os.environ.setdefault("OPENAI_API_KEY", "test-placeholder")

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from web.template_compiler import (
    compile_section_prompt,
    compile_rag_query,
    depth_to_retrieval_params,
    compile_framework_prompt,
    get_runnable_section_configs,
    build_custom_field_prompt_addendum,
    compile_template_for_generation,
)
from web.template_schema import (
    CustomField,
    FrameworkConfig,
    FrameworkDimension,
    SectionConfig,
    TemplateConfig,
)

pytestmark = pytest.mark.asyncio


# =============================================================================
# Helpers
# =============================================================================

def _make_active_template() -> TemplateConfig:
    """Standard template with all 10 active sections, no emphasis."""
    return TemplateConfig.create_default("pre-seed", "hardware")


def _make_section_with_emphasis(emphasis: str = "focus on hardware manufacturing") -> SectionConfig:
    return SectionConfig(section_id="management_team", order=1, emphasis=emphasis)


def _make_section_no_emphasis() -> SectionConfig:
    return SectionConfig(section_id="management_team", order=1)


def _make_custom_framework() -> FrameworkConfig:
    return FrameworkConfig(
        name="4 Pillars",
        description="Our custom evaluation framework",
        dimensions=[
            FrameworkDimension(
                display_name="Team",
                description="Team strength and expertise",
                source_sections=["management_team"],
                order=1,
            ),
            FrameworkDimension(
                display_name="Market",
                description="Market size and dynamics",
                source_sections=["market_opportunity"],
                order=2,
            ),
            FrameworkDimension(
                display_name="Product",
                description="Product and technology differentiation",
                source_sections=["product_technology", "moat_defensibility"],
                order=3,
            ),
            FrameworkDimension(
                display_name="Traction",
                description="Commercial traction and momentum",
                source_sections=["traction_momentum"],
                order=4,
            ),
        ],
    )


def _mock_llm_response(terms: list) -> mock.MagicMock:
    import json
    resp = mock.MagicMock()
    resp.content = [mock.MagicMock()]
    resp.content[0].text = json.dumps(terms)
    return resp


def _make_mock_anthropic_module(mock_client):
    """Build a fake anthropic module for sys.modules injection."""
    mod = mock.MagicMock()
    mod.Anthropic.return_value = mock_client
    return mod


# =============================================================================
# Tests 1–5: compile_section_prompt
# =============================================================================

async def test_compile_section_prompt_returns_base_when_no_emphasis():
    section = _make_section_no_emphasis()
    base = "You are a team analyst."
    result = compile_section_prompt(section, base)
    assert result == base


async def test_compile_section_prompt_appends_emphasis_block():
    section = _make_section_with_emphasis("focus on hardware manufacturing")
    base = "You are a team analyst."
    result = compile_section_prompt(section, base)
    assert result != base
    assert "focus on hardware manufacturing" in result
    assert result.startswith(base)


async def test_compile_section_prompt_contains_fund_specific_emphasis():
    section = _make_section_with_emphasis("focus on hardware manufacturing")
    result = compile_section_prompt(section, "base prompt")
    assert "FUND-SPECIFIC EMPHASIS" in result


async def test_compile_section_prompt_does_not_mutate_base_prompt():
    section = _make_section_with_emphasis("some emphasis")
    base = "original base"
    original = base
    compile_section_prompt(section, base)
    assert base == original


async def test_compile_section_prompt_truncates_emphasis_at_500():
    # Use a sentinel suffix that would only appear if truncation did NOT happen
    long_emphasis = "a" * 500 + "OVERFLOW_SENTINEL"
    section = SectionConfig(section_id="management_team", order=1, emphasis="placeholder")
    object.__setattr__(section, "emphasis", long_emphasis)
    result = compile_section_prompt(section, "base")
    assert "OVERFLOW_SENTINEL" not in result
    assert "a" * 500 in result


# =============================================================================
# Tests 6–10: compile_rag_query
# =============================================================================

async def test_compile_rag_query_returns_base_when_no_emphasis():
    section = _make_section_no_emphasis()
    base = ["query 1", "query 2"]
    result = await compile_rag_query(section, base, cache={})
    assert result == base


async def test_compile_rag_query_returns_base_plus_one_when_emphasis():
    section = _make_section_with_emphasis("focus on hardware manufacturing founders")
    base = ["query 1", "query 2"]
    mock_resp = _mock_llm_response(["hardware", "manufacturing", "founders"])
    mock_client = mock.MagicMock()
    mock_client.messages.create.return_value = mock_resp
    with mock.patch.dict(sys.modules, {"anthropic": _make_mock_anthropic_module(mock_client)}):
        result = await compile_rag_query(section, base, cache={})
    assert len(result) == len(base) + 1


async def test_compile_rag_query_does_not_modify_base_queries_in_place():
    section = _make_section_with_emphasis("emphasis text here extra words")
    base = ["q1", "q2"]
    original = list(base)
    mock_resp = _mock_llm_response(["emphasis", "extra"])
    mock_client = mock.MagicMock()
    mock_client.messages.create.return_value = mock_resp
    with mock.patch.dict(sys.modules, {"anthropic": _make_mock_anthropic_module(mock_client)}):
        await compile_rag_query(section, base, cache={})
    assert base == original


async def test_compile_rag_query_fallback_when_llm_raises():
    section = _make_section_with_emphasis("technical hardware founders manufacturing experience")
    mock_client = mock.MagicMock()
    mock_client.messages.create.side_effect = Exception("LLM unavailable")
    with mock.patch.dict(sys.modules, {"anthropic": _make_mock_anthropic_module(mock_client)}):
        result = await compile_rag_query(section, [], cache={})
    assert len(result) == 1
    assert result[0]  # non-empty keyword string


async def test_compile_rag_query_uses_cache_on_second_call():
    section = _make_section_with_emphasis("hardware manufacturing experience")
    mock_resp = _mock_llm_response(["hardware", "manufacturing"])
    call_count = {"n": 0}

    def counting_create(*args, **kwargs):
        call_count["n"] += 1
        return mock_resp

    mock_client = mock.MagicMock()
    mock_client.messages.create.side_effect = counting_create

    cache = {}
    with mock.patch.dict(sys.modules, {"anthropic": _make_mock_anthropic_module(mock_client)}):
        await compile_rag_query(section, [], cache=cache)
        await compile_rag_query(section, [], cache=cache)

    assert call_count["n"] == 1


# =============================================================================
# Tests 11–14: depth_to_retrieval_params
# =============================================================================

async def test_depth_to_retrieval_params_snapshot_lower_than_standard():
    snap = depth_to_retrieval_params("snapshot", "management_team")
    std = depth_to_retrieval_params("standard", "management_team")
    assert snap["top_k_per_query"] < std["top_k_per_query"]


async def test_depth_to_retrieval_params_deep_dive_sets_use_multi_query():
    result = depth_to_retrieval_params("deep_dive", "management_team")
    assert result["use_multi_query"] is True


async def test_depth_to_retrieval_params_standard_use_multi_query_false():
    result = depth_to_retrieval_params("standard", "management_team")
    assert result["use_multi_query"] is False


async def test_depth_to_retrieval_params_deep_dive_max_output_tokens():
    result = depth_to_retrieval_params("deep_dive", "management_team")
    assert result["max_output_tokens"] == 3500


# =============================================================================
# Tests 15–18: compile_framework_prompt
# =============================================================================

async def test_compile_framework_prompt_none_returns_nonempty_with_management():
    result = compile_framework_prompt(None)
    assert result
    assert "Management" in result


async def test_compile_framework_prompt_custom_framework_contains_team():
    fw = _make_custom_framework()
    result = compile_framework_prompt(fw)
    assert "Team" in result


async def test_compile_framework_prompt_custom_does_not_contain_5ms():
    fw = _make_custom_framework()
    result = compile_framework_prompt(fw)
    assert "5 M's" not in result


async def test_compile_framework_prompt_always_contains_no_citation_markers():
    assert "Do NOT include citation markers" in compile_framework_prompt(None)
    assert "Do NOT include citation markers" in compile_framework_prompt(_make_custom_framework())


# =============================================================================
# Tests 19–22: get_runnable_section_configs
# =============================================================================

async def test_get_runnable_section_configs_returns_all_10_for_active_template():
    template = _make_active_template()
    runnable, skipped = get_runnable_section_configs(template)
    assert len(runnable) == 10
    assert skipped == []


async def test_get_runnable_section_configs_includes_newly_active_unit_economics():
    """unit_economics is now active; it is runnable when enabled=True."""
    template = _make_active_template()
    active_section = SectionConfig(
        section_id="unit_economics",
        order=11,
        enabled=True,
    )
    template.sections.append(active_section)
    runnable, skipped = get_runnable_section_configs(template)
    runnable_ids = {s.section_id for s in runnable}
    assert "unit_economics" in runnable_ids
    assert skipped == []


async def test_get_runnable_section_configs_produces_no_skipped_when_all_active():
    """No skipped notes when all enabled sections are active."""
    template = _make_active_template()
    active_section = SectionConfig(section_id="unit_economics", order=11, enabled=True)
    template.sections.append(active_section)
    _, skipped = get_runnable_section_configs(template)
    assert skipped == []


async def test_get_runnable_section_configs_disabled_section_not_in_runnable():
    """Disabled sections are excluded from runnable regardless of prompt_status."""
    template = _make_active_template()
    disabled = SectionConfig(section_id="unit_economics", order=11, enabled=False)
    template.sections.append(disabled)
    runnable, skipped = get_runnable_section_configs(template)
    runnable_ids = {s.section_id for s in runnable}
    assert "unit_economics" not in runnable_ids
    assert skipped == []  # disabled sections don't generate skipped notes


# =============================================================================
# Tests 23–25: build_custom_field_prompt_addendum
# =============================================================================

async def test_build_custom_field_prompt_addendum_empty_list_returns_empty():
    result = build_custom_field_prompt_addendum([])
    assert result == ""


async def test_build_custom_field_prompt_addendum_includes_field_id_and_name():
    field = CustomField(
        display_name="Founding Story",
        description="Brief description of founding origin",
        field_type="text",
        target_section="management_team",
    )
    result = build_custom_field_prompt_addendum([field])
    assert field.field_id in result
    assert "Founding Story" in result


async def test_build_custom_field_prompt_addendum_contains_header():
    field = CustomField(
        display_name="IP Status",
        description="Current patent filing status",
        field_type="text",
        target_section="product_technology",
    )
    result = build_custom_field_prompt_addendum([field])
    assert "ADDITIONAL EXTRACTION FIELDS" in result


# =============================================================================
# Tests 26–29: compile_template_for_generation
# =============================================================================

async def test_compile_template_for_generation_returns_all_expected_keys():
    template = _make_active_template()
    result = await compile_template_for_generation(
        template,
        base_specialist_prompts={},
        base_section_queries={},
        keyword_cache={},
    )
    expected_keys = {
        "runnable_sections", "skipped_notes", "compiled_prompts",
        "compiled_queries", "retrieval_params", "framework_prompt_block",
        "output_style", "generation_defaults",
    }
    assert expected_keys == set(result.keys())


async def test_compile_template_for_generation_compiled_prompts_has_emphasis_block():
    template = _make_active_template()
    mgmt = template.get_section("management_team")
    object.__setattr__(mgmt, "emphasis", "look for serial hardware entrepreneurs")

    mock_resp = _mock_llm_response(["hardware", "entrepreneurs"])
    mock_client = mock.MagicMock()
    mock_client.messages.create.return_value = mock_resp

    with mock.patch.dict(sys.modules, {"anthropic": _make_mock_anthropic_module(mock_client)}):
        result = await compile_template_for_generation(
            template,
            base_specialist_prompts={"Management Team": "base prompt"},
            base_section_queries={},
            keyword_cache={},
        )

    assert "FUND-SPECIFIC EMPHASIS" in result["compiled_prompts"]["management_team"]


async def test_compile_template_for_generation_skipped_notes_empty_for_active_template():
    template = _make_active_template()
    result = await compile_template_for_generation(
        template,
        base_specialist_prompts={},
        base_section_queries={},
        keyword_cache={},
    )
    assert result["skipped_notes"] == []


async def test_compile_template_for_generation_uses_cache_shared_across_calls():
    """LLM should be called only once per unique emphasis across two invocations."""
    template = _make_active_template()
    emphasis = "hardware manufacturing deep technical founders"
    mgmt = template.get_section("management_team")
    object.__setattr__(mgmt, "emphasis", emphasis)

    mock_resp = _mock_llm_response(["hardware", "manufacturing", "technical"])
    call_count = {"n": 0}

    def counting_create(*args, **kwargs):
        call_count["n"] += 1
        return mock_resp

    mock_client = mock.MagicMock()
    mock_client.messages.create.side_effect = counting_create

    shared_cache = {}
    with mock.patch.dict(sys.modules, {"anthropic": _make_mock_anthropic_module(mock_client)}):
        await compile_template_for_generation(
            template,
            base_specialist_prompts={},
            base_section_queries={},
            keyword_cache=shared_cache,
        )
        await compile_template_for_generation(
            template,
            base_specialist_prompts={},
            base_section_queries={},
            keyword_cache=shared_cache,
        )

    assert call_count["n"] == 1

# =============================================================================
# Tests 30–34: depth_to_retrieval_params — target_length multiplier
# =============================================================================

async def test_depth_to_retrieval_params_snapshot_concise_max_tokens():
    result = depth_to_retrieval_params("snapshot", "management_team", "concise")
    assert result["max_output_tokens"] == int(800 * 0.4)  # 320


async def test_depth_to_retrieval_params_standard_comprehensive_max_tokens():
    result = depth_to_retrieval_params("standard", "management_team", "comprehensive")
    assert result["max_output_tokens"] == int(2000 * 1.5)  # 3000


async def test_depth_to_retrieval_params_deep_dive_standard_unchanged():
    result = depth_to_retrieval_params("deep_dive", "management_team", "standard")
    assert result["max_output_tokens"] == 3500


async def test_depth_to_retrieval_params_target_length_does_not_affect_top_k():
    concise = depth_to_retrieval_params("standard", "management_team", "concise")
    standard = depth_to_retrieval_params("standard", "management_team", "standard")
    assert concise["top_k_per_query"] == standard["top_k_per_query"]


async def test_compile_template_for_generation_concise_lower_max_output_tokens():
    """All max_output_tokens under concise must be strictly less than standard."""
    from web.template_schema import OutputStyleConfig

    template_concise = _make_active_template()
    template_concise.output_style.target_length = "concise"

    template_standard = _make_active_template()
    template_standard.output_style.target_length = "standard"

    result_concise = await compile_template_for_generation(
        template_concise, base_specialist_prompts={}, base_section_queries={}, keyword_cache={}
    )
    result_standard = await compile_template_for_generation(
        template_standard, base_specialist_prompts={}, base_section_queries={}, keyword_cache={}
    )

    for sid in result_concise["retrieval_params"]:
        assert result_concise["retrieval_params"][sid]["max_output_tokens"] < \
               result_standard["retrieval_params"][sid]["max_output_tokens"], \
               f"Section {sid}: concise tokens not less than standard"
