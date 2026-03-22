"""
Section Registry — authoritative source of all memo sections in the system.

New section types (SaaS, AI, fintech, biotech, etc.) are added here without
any changes to the template schema. The template schema validates section_ids
against this registry.
"""

from typing import Dict, List, Literal, Optional, Union
from pydantic import BaseModel


# =============================================================================
# SECTION DEFINITION MODEL
# =============================================================================

class SectionDefinition(BaseModel):
    section_id: str
    canonical_name: str
    specialist_prompt_key: str
    schema_class: str

    applicable_focuses: Union[Literal["all"], List[str]]
    applicable_stages: Union[Literal["all"], List[str]]

    category: Literal["universal", "revenue_model", "technology", "gtm", "risk"]

    prompt_status: Literal["active", "coming_soon", "pending_review", "rejected"] = "active"
    default_depth: Literal["snapshot", "standard", "deep_dive"] = "standard"
    default_enabled: bool = True


# =============================================================================
# SECTION REGISTRY — 15 entries (10 active + 5 coming_soon)
# =============================================================================

SECTION_REGISTRY: Dict[str, SectionDefinition] = {

    # ── Active sections (all focuses, all stages) ─────────────────────────────

    "executive_summary": SectionDefinition(
        section_id="executive_summary",
        canonical_name="Executive Summary",
        specialist_prompt_key="Executive Summary",
        schema_class="ExecutiveSummary",
        applicable_focuses="all",
        applicable_stages="all",
        category="universal",
    ),
    "management_team": SectionDefinition(
        section_id="management_team",
        canonical_name="Management Team",
        specialist_prompt_key="Management Team",
        schema_class="ManagementTeam",
        applicable_focuses="all",
        applicable_stages="all",
        category="universal",
    ),
    "market_opportunity": SectionDefinition(
        section_id="market_opportunity",
        canonical_name="Market Opportunity",
        specialist_prompt_key="Market Opportunity",
        schema_class="MarketOpportunity",
        applicable_focuses="all",
        applicable_stages="all",
        category="universal",
    ),
    "business_model": SectionDefinition(
        section_id="business_model",
        canonical_name="Business Model",
        specialist_prompt_key="Business Model",
        schema_class="BusinessModel",
        applicable_focuses="all",
        applicable_stages="all",
        category="revenue_model",
    ),
    "product_technology": SectionDefinition(
        section_id="product_technology",
        canonical_name="Product & Technology",
        specialist_prompt_key="Product & Technology",
        schema_class="ProductTechnology",
        applicable_focuses="all",
        applicable_stages="all",
        category="technology",
    ),
    "gtm_strategy": SectionDefinition(
        section_id="gtm_strategy",
        canonical_name="Go-To-Market Strategy",
        specialist_prompt_key="Go-To-Market Strategy",
        schema_class="GTMStrategy",
        applicable_focuses="all",
        applicable_stages="all",
        category="gtm",
    ),
    "traction_momentum": SectionDefinition(
        section_id="traction_momentum",
        canonical_name="Traction & Momentum",
        specialist_prompt_key="Traction & Momentum",
        schema_class="TractionMomentum",
        applicable_focuses="all",
        applicable_stages="all",
        category="universal",
    ),
    "competitive_landscape": SectionDefinition(
        section_id="competitive_landscape",
        canonical_name="Competitive Landscape",
        specialist_prompt_key="Competitive Landscape",
        schema_class="CompetitiveLandscape",
        applicable_focuses="all",
        applicable_stages="all",
        category="universal",
    ),
    "moat_defensibility": SectionDefinition(
        section_id="moat_defensibility",
        canonical_name="Moat & Defensibility",
        specialist_prompt_key="Moat & Defensibility",
        schema_class="MoatDefensibility",
        applicable_focuses="all",
        applicable_stages="all",
        category="universal",
    ),
    "risks_open_questions": SectionDefinition(
        section_id="risks_open_questions",
        canonical_name="Risks & Open Questions",
        specialist_prompt_key="Risks & Open Questions",
        schema_class="RisksOpenQuestions",
        applicable_focuses="all",
        applicable_stages="all",
        category="risk",
    ),

    # ── Coming-soon sections (focus/stage-specific, no prompt yet) ────────────

    "unit_economics": SectionDefinition(
        section_id="unit_economics",
        canonical_name="Unit Economics",
        specialist_prompt_key="unit_economics",
        schema_class="UnitEconomics",
        applicable_focuses=["software", "ai-ml", "marketplace"],
        applicable_stages="all",
        category="revenue_model",
        prompt_status="active",
        default_enabled=True,
    ),
    "ai_model_architecture": SectionDefinition(
        section_id="ai_model_architecture",
        canonical_name="AI Model Architecture",
        specialist_prompt_key="ai_model_architecture",
        schema_class="AIModelArchitecture",
        applicable_focuses=["ai-ml"],
        applicable_stages="all",
        category="technology",
        prompt_status="active",
        default_enabled=True,
    ),
    "product_led_growth": SectionDefinition(
        section_id="product_led_growth",
        canonical_name="Product-Led Growth",
        specialist_prompt_key="product_led_growth",
        schema_class="ProductLedGrowth",
        applicable_focuses=["software", "ai-ml", "marketplace"],
        applicable_stages="all",
        category="gtm",
        prompt_status="active",
        default_enabled=True,
    ),
    "saas_metrics": SectionDefinition(
        section_id="saas_metrics",
        canonical_name="SaaS Metrics",
        specialist_prompt_key="saas_metrics",
        schema_class="SaaSMetrics",
        applicable_focuses=["software", "ai-ml"],
        applicable_stages="all",
        category="revenue_model",
        prompt_status="active",
        default_enabled=True,
    ),
    "developer_ecosystem": SectionDefinition(
        section_id="developer_ecosystem",
        canonical_name="Developer Ecosystem",
        specialist_prompt_key="developer_ecosystem",
        schema_class="DeveloperEcosystem",
        applicable_focuses=["software", "ai-ml"],
        applicable_stages="all",
        category="gtm",
        prompt_status="active",
        default_enabled=True,
    ),

    # ── Focus-specific variants ───────────────────────────────────────────────
    # These replace the generic product_technology / business_model / gtm_strategy
    # entries for software and ai-ml focuses. The generic entries remain as the
    # hardtech/hardware defaults for focuses without a specific variant.

    "product_technology__saas": SectionDefinition(
        section_id="product_technology__saas",
        canonical_name="Product & Technology",
        specialist_prompt_key="product_technology__saas",
        schema_class="ProductTechnologySaaS",
        applicable_focuses=["software"],
        applicable_stages="all",
        category="technology",
        prompt_status="active",
        default_enabled=True,
    ),
    "product_technology__ai": SectionDefinition(
        section_id="product_technology__ai",
        canonical_name="Product & Technology",
        specialist_prompt_key="product_technology__ai",
        schema_class="ProductTechnologyAI",
        applicable_focuses=["ai-ml"],
        applicable_stages="all",
        category="technology",
        prompt_status="active",
        default_enabled=True,
    ),
    "business_model__saas": SectionDefinition(
        section_id="business_model__saas",
        canonical_name="Business Model",
        specialist_prompt_key="business_model__saas",
        schema_class="BusinessModelSaaS",
        applicable_focuses=["software"],
        applicable_stages="all",
        category="revenue_model",
        prompt_status="active",
        default_enabled=True,
    ),
    "business_model__ai": SectionDefinition(
        section_id="business_model__ai",
        canonical_name="Business Model",
        specialist_prompt_key="business_model__ai",
        schema_class="BusinessModelAI",
        applicable_focuses=["ai-ml"],
        applicable_stages="all",
        category="revenue_model",
        prompt_status="active",
        default_enabled=True,
    ),
    "gtm_strategy__saas": SectionDefinition(
        section_id="gtm_strategy__saas",
        canonical_name="Go-To-Market Strategy",
        specialist_prompt_key="gtm_strategy__saas",
        schema_class="GTMStrategySaaS",
        applicable_focuses=["software"],
        applicable_stages="all",
        category="gtm",
        prompt_status="active",
        default_enabled=True,
    ),
    "gtm_strategy__ai": SectionDefinition(
        section_id="gtm_strategy__ai",
        canonical_name="Go-To-Market Strategy",
        specialist_prompt_key="gtm_strategy__ai",
        schema_class="GTMStrategyAI",
        applicable_focuses=["ai-ml"],
        applicable_stages="all",
        category="gtm",
        prompt_status="active",
        default_enabled=True,
    ),
}


# =============================================================================
# REGISTRY HELPER FUNCTIONS
# =============================================================================

def _novel_section_to_definition(row: dict) -> SectionDefinition:
    """Convert a novel_sections DB row to a SectionDefinition."""
    return SectionDefinition(
        section_id=row["section_id"],
        canonical_name=row["canonical_name"],
        specialist_prompt_key=row["section_id"],
        schema_class=row["section_id"],
        applicable_focuses="all",
        applicable_stages="all",
        category="universal",
        prompt_status=row.get("prompt_status", "pending_review"),
        default_depth="standard",
        default_enabled=True,
    )


def get_active_sections() -> Dict[str, SectionDefinition]:
    """Returns only entries where prompt_status == 'active'."""
    return {k: v for k, v in get_all_sections().items() if v.prompt_status == "active"}


def get_all_sections() -> Dict[str, SectionDefinition]:
    """Returns all entries: in-memory registry merged with DB-persisted novel sections."""
    result = dict(SECTION_REGISTRY)
    try:
        from web.database import list_novel_sections_sync
        novel_rows = list_novel_sections_sync()
        for row in novel_rows:
            sid = row["section_id"]
            if sid not in result:  # in-memory takes precedence on collision
                result[sid] = _novel_section_to_definition(row)
    except Exception:
        pass  # DB unavailable (e.g. during tests without DB) — return in-memory only
    return result


def get_sections_for_context(
    focus: str = "",
    stage: str = "",
    tech_stack: list[str] | None = None,
) -> Dict[str, SectionDefinition]:
    """
    Returns active sections applicable to the given focus and stage.

    A section qualifies if:
      - Its applicable_focuses is "all" OR focus is in applicable_focuses
      - Its applicable_stages is "all" OR stage is in applicable_stages
      - Its prompt_status is "active"

    When tech_stack is provided (non-None, non-empty), returns the union of
    sections across all values in tech_stack using the existing focus-matching
    logic. A section is included if any item in tech_stack matches its
    applicable_focuses, or if applicable_focuses == "all". Deduplicates by
    section_id, preserving first-encountered order.

    Focus and stage are free-form strings. Novel values (e.g. "fintech") return
    all "all"-tagged sections until specialized sections are registered for them.
    The existing single-focus call signature continues to work unchanged.
    """
    if tech_stack:
        result: Dict[str, SectionDefinition] = {}
        for focus_item in tech_stack:
            for k, v in get_all_sections().items():
                if k in result:
                    continue
                if v.prompt_status != "active":
                    continue
                focus_match = v.applicable_focuses == "all" or (
                    isinstance(v.applicable_focuses, list) and focus_item in v.applicable_focuses
                )
                stage_match = v.applicable_stages == "all" or (
                    isinstance(v.applicable_stages, list) and stage in v.applicable_stages
                )
                if focus_match and stage_match:
                    result[k] = v
        return result

    result = {}
    for k, v in get_all_sections().items():
        if v.prompt_status != "active":
            continue
        focus_match = v.applicable_focuses == "all" or (
            isinstance(v.applicable_focuses, list) and focus in v.applicable_focuses
        )
        stage_match = v.applicable_stages == "all" or (
            isinstance(v.applicable_stages, list) and stage in v.applicable_stages
        )
        if focus_match and stage_match:
            result[k] = v
    return result


def get_sections_for_focus(focus: str) -> Dict[str, SectionDefinition]:
    """
    Returns active sections applicable to the given focus, across all stages.
    Convenience wrapper around get_sections_for_context.
    """
    return get_sections_for_context(focus=focus, stage="all")


def get_section(section_id: str) -> Optional[SectionDefinition]:
    """Returns a single entry by section_id. Checks in-memory first, then DB."""
    if section_id in SECTION_REGISTRY:
        return SECTION_REGISTRY[section_id]
    try:
        from web.database import list_novel_sections_sync
        for row in list_novel_sections_sync():
            if row["section_id"] == section_id:
                return _novel_section_to_definition(row)
    except Exception:
        pass
    return None
