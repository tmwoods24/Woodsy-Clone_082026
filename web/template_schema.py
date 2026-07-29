"""
TemplateConfig schema — Phase 1.2

Defines the Pydantic models for memo template configuration.
Imports registry helpers from web/section_registry.py.
Do not import from schemas.py or other Woodsy modules.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field, field_validator, model_validator

from web.section_registry import get_section, get_sections_for_context


# Pricing in USD per million tokens — update when model pricing changes
_PRICING: dict[str, dict[str, float]] = {
    "claude-haiku-4-5-20251001": {"input": 1.00, "output": 5.00},
    "claude-haiku-4-5":          {"input": 1.00, "output": 5.00},
    "claude-sonnet-5":           {"input": 3.00, "output": 15.00},
    "claude-opus-5":             {"input": 5.00, "output": 25.00},
    "gpt-5.6-sol":               {"input": 5.00, "output": 30.00},
    "gpt-5.6":                   {"input": 5.00, "output": 30.00},
    "gpt-5.6-luna":              {"input": 1.00, "output": 6.00},
}
_DEFAULT_PRICING = {"input": 3.00, "output": 15.00}


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


# =============================================================================
# T6: CustomField
# =============================================================================

class CustomField(BaseModel):
    field_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    display_name: str
    description: str
    field_type: Literal["text", "boolean", "list"]
    target_section: str

    @field_validator("field_id", mode="before")
    @classmethod
    def coerce_empty_field_id(cls, v: str) -> str:
        if isinstance(v, str) and v == "":
            return str(uuid.uuid4())
        return v

    @field_validator("display_name", mode="before")
    @classmethod
    def validate_display_name(cls, v: str) -> str:
        v = str(v).strip()
        if len(v) > 60:
            raise ValueError("display_name must be 60 chars or fewer")
        return v

    @field_validator("description", mode="before")
    @classmethod
    def validate_description(cls, v: str) -> str:
        if len(str(v)) > 200:
            raise ValueError("description must be 200 chars or fewer")
        return v


# =============================================================================
# T7: SectionConfig
# =============================================================================

class SectionConfig(BaseModel):
    section_id: str
    display_name: str = ""
    specialist_prompt_key: str = ""   # locked — auto-populated from registry
    schema_class: str = ""            # locked — auto-populated from registry
    prompt_status: str = ""           # locked — auto-populated from registry
    enabled: bool = True
    order: int
    depth: Literal["snapshot", "standard", "deep_dive"] = "standard"
    emphasis: Optional[str] = None
    output_length: Literal["brief", "standard", "extended"] = "standard"
    source_weighting: Literal["research_priority", "equal"] = "research_priority"
    custom_fields: List[CustomField] = Field(default_factory=list)

    @model_validator(mode="before")
    @classmethod
    def populate_from_registry(cls, data):
        if not isinstance(data, dict):
            return data
        section_id = data.get("section_id")
        if not section_id:
            return data
        defn = get_section(section_id)
        if defn is None:
            raise ValueError(
                f"section_id '{section_id}' is not registered. Check "
                "SECTION_REGISTRY in web/section_registry.py."
            )
        # Locked — always set from registry, cannot be overridden
        data["specialist_prompt_key"] = defn.specialist_prompt_key
        data["schema_class"] = defn.schema_class
        data["prompt_status"] = defn.prompt_status
        # display_name — populate from canonical_name if not provided
        if not data.get("display_name"):
            data["display_name"] = defn.canonical_name
        # depth — default from registry only if not explicitly provided
        if "depth" not in data or data["depth"] is None:
            data["depth"] = defn.default_depth
        return data

    @field_validator("order")
    @classmethod
    def validate_order(cls, v: int) -> int:
        if v < 1:
            raise ValueError("order must be >= 1")
        return v

    @field_validator("emphasis", mode="before")
    @classmethod
    def validate_emphasis(cls, v) -> Optional[str]:
        if v is None:
            return None
        v = str(v).strip()
        if v == "":
            return None
        if len(v) > 500:
            raise ValueError("emphasis must be 500 chars or fewer")
        return v

    @field_validator("custom_fields")
    @classmethod
    def validate_custom_fields(cls, v: list, info) -> list:
        if len(v) > 3:
            section_id = info.data.get("section_id", "unknown")
            raise ValueError(
                f"Section '{section_id}' has {len(v)} custom fields. Maximum is 3."
            )
        return v

    @property
    def is_runnable(self) -> bool:
        return self.prompt_status == "active" and self.enabled


# =============================================================================
# T8: FrameworkDimension + FrameworkConfig
# =============================================================================

class FrameworkDimension(BaseModel):
    dimension_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    display_name: str
    description: str
    source_sections: List[str]
    order: int

    @field_validator("dimension_id", mode="before")
    @classmethod
    def coerce_empty_dimension_id(cls, v: str) -> str:
        if isinstance(v, str) and v == "":
            return str(uuid.uuid4())
        return v

    @field_validator("display_name", mode="before")
    @classmethod
    def validate_display_name(cls, v: str) -> str:
        v = str(v).strip()
        if len(v) > 40:
            raise ValueError("display_name must be 40 chars or fewer")
        return v

    @field_validator("description", mode="before")
    @classmethod
    def validate_description(cls, v: str) -> str:
        if len(str(v)) > 200:
            raise ValueError("description must be 200 chars or fewer")
        return v

    @field_validator("source_sections")
    @classmethod
    def validate_source_sections(cls, v: list) -> list:
        if len(v) < 1:
            raise ValueError("source_sections must have at least 1 item")
        if len(v) > 5:
            raise ValueError("source_sections must have at most 5 items")
        return v

    @field_validator("order")
    @classmethod
    def validate_order(cls, v: int) -> int:
        if v < 1:
            raise ValueError("order must be >= 1")
        return v


class FrameworkConfig(BaseModel):
    name: str
    description: Optional[str] = None
    dimensions: List[FrameworkDimension]

    @field_validator("name", mode="before")
    @classmethod
    def validate_name(cls, v: str) -> str:
        v = str(v).strip()
        if len(v) > 60:
            raise ValueError("name must be 60 chars or fewer")
        return v

    @field_validator("description", mode="before")
    @classmethod
    def validate_description(cls, v) -> Optional[str]:
        if v is None:
            return None
        if len(str(v)) > 200:
            raise ValueError("description must be 200 chars or fewer")
        return v

    @field_validator("dimensions")
    @classmethod
    def validate_dimensions_count(cls, v: list) -> list:
        n = len(v)
        if n < 3 or n > 7:
            raise ValueError(
                f"Framework must have between 3 and 7 dimensions (got {n}). "
                "Fewer than 3 produces thin synthesis; more than 7 creates "
                "IC cognitive overload."
            )
        return v

    @model_validator(mode="after")
    def validate_unique_display_names(self) -> "FrameworkConfig":
        seen = set()
        for dim in self.dimensions:
            if dim.display_name in seen:
                raise ValueError(
                    f"Framework dimension display names must be unique. "
                    f"Duplicate found: '{dim.display_name}'"
                )
            seen.add(dim.display_name)
        return self


# =============================================================================
# T9: OutputStyleConfig
# =============================================================================

class OutputStyleConfig(BaseModel):
    citation_style: Literal["inline", "footnote", "none"] = "inline"
    citation_format: str = "({category}, {document_name}, pg. {page})"
    tone: Literal["neutral_analytical", "direct", "conservative"] = "neutral_analytical"
    target_length: Literal["concise", "standard", "comprehensive"] = "standard"
    add_cross_section_analysis: bool = True
    add_coherence_note: bool = True
    cross_section_checks: List[str] = Field(default_factory=lambda: [
        "tam_sam_consistency",
        "trl_vs_gtm_timeline",
        "team_gaps_vs_execution_risks",
        "competitive_vs_moat",
        "traction_claims_consistency",
        "sales_cycle_vs_revenue_assumptions",
        "pain_severity_vs_willingness_to_pay",
    ])


# =============================================================================
# T10: GuidedRouteTags
# =============================================================================

class GuidedRouteTags(BaseModel):
    """
    Stage, focus, and vertical tags describing which fund contexts a template
    is appropriate for. All fields are free-form strings — the valid set
    expands automatically as new sections and stages are registered.
    """
    stage: List[str] = Field(default_factory=list)
    focus: List[str] = Field(default_factory=list)
    verticals: List[str] = Field(default_factory=list)
    tech_stack: List[str] = Field(default_factory=list)
    # e.g. ["hardware", "software", "ai-ml"] — maps to section registry applicable_focuses
    focus_category: str = Field(default="")
    # snake_case focus ID e.g. "technology_infrastructure"
    diligence_lenses: List[str] = Field(default_factory=list)
    # list of selected lens_ids e.g. ["net_retention_expansion", "enterprise_sales_efficiency"]
    sub_vertical: str = Field(default="")

    @field_validator("verticals")
    @classmethod
    def validate_verticals(cls, v: list) -> list:
        if len(v) > 20:
            raise ValueError("verticals must have at most 20 items")
        for item in v:
            if len(item) > 40:
                raise ValueError(f"vertical '{item}' must be 40 chars or fewer")
        return v


# =============================================================================
# T11: TemplateConfig
# =============================================================================

class TemplateConfig(BaseModel):
    schema_version: str = "1.0.0"
    template_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: Optional[str] = None
    is_system: bool = False
    is_default: bool = False
    org_id: Optional[str] = None
    created_by: Optional[str] = None
    created_at: datetime = Field(default_factory=_utc_now)
    updated_at: datetime = Field(default_factory=_utc_now)
    guided_route_tags: Optional[GuidedRouteTags] = None
    sections: List[SectionConfig]
    framework: Optional[FrameworkConfig] = None
    output_style: OutputStyleConfig = Field(default_factory=OutputStyleConfig)
    generation_defaults: dict = Field(default_factory=lambda: {
        "model": "claude-sonnet-5",
        "use_synthesis_pass": True,
        "use_enrichment": True,
        "parallel_section_extraction": True,
    })
    deal_profile_chat: Optional[dict] = None

    @field_validator("name", mode="before")
    @classmethod
    def validate_name(cls, v: str) -> str:
        v = str(v).strip()
        if not v:
            raise ValueError("name is required")
        if len(v) > 80:
            raise ValueError("name must be 80 chars or fewer")
        return v

    @field_validator("description", mode="before")
    @classmethod
    def validate_description(cls, v) -> Optional[str]:
        if v is None:
            return None
        if len(str(v)) > 400:
            raise ValueError("description must be 400 chars or fewer")
        return v

    @model_validator(mode="after")
    def cross_field_validation(self) -> "TemplateConfig":
        section_ids = [s.section_id for s in self.sections]

        # 1. At least one enabled section
        if not any(s.enabled for s in self.sections):
            raise ValueError("TemplateConfig must have at least one enabled section.")

        # 2. Unique order values
        seen_orders: set = set()
        for s in self.sections:
            if s.order in seen_orders:
                raise ValueError(f"Duplicate order value {s.order} found in sections.")
            seen_orders.add(s.order)

        # 3. Unique section_ids
        seen_ids: set = set()
        for sid in section_ids:
            if sid in seen_ids:
                raise ValueError(f"Duplicate section_id '{sid}' found in sections.")
            seen_ids.add(sid)

        # 4. Framework dimension source_sections exist in template sections
        if self.framework is not None:
            for dim in self.framework.dimensions:
                for sid in dim.source_sections:
                    if sid not in section_ids:
                        raise ValueError(
                            f"Framework dimension '{dim.display_name}' references "
                            f"section_id '{sid}' which does not exist in this "
                            "template's sections."
                        )

        # 5. CustomField target_section exists in template sections
        for section in self.sections:
            for cf in section.custom_fields:
                if cf.target_section not in section_ids:
                    raise ValueError(
                        f"CustomField '{cf.display_name}' in section "
                        f"'{section.section_id}' references unknown "
                        f"target_section '{cf.target_section}'."
                    )

        return self

    # ── Class methods ──────────────────────────────────────────────────────────

    @classmethod
    def create_default(cls, stage: str, focus: str) -> "TemplateConfig":
        """
        Returns a TemplateConfig populated with sections appropriate for the
        given stage and focus. Sections are ordered 1-N in canonical registry
        order. Framework is left as None — it must be configured explicitly
        through the guided route, memo upload analysis, or the editor.
        """
        sections_map = get_sections_for_context(focus=focus, stage=stage)
        sections = [
            SectionConfig(section_id=sid, order=i + 1)
            for i, sid in enumerate(sections_map.keys())
        ]
        return cls(
            name=f"Default Template ({focus}, {stage})",
            sections=sections,
            framework=None,
        )

    # ── Instance methods ───────────────────────────────────────────────────────

    def get_enabled_sections(self) -> List[SectionConfig]:
        """Returns enabled sections sorted by order."""
        return sorted(
            [s for s in self.sections if s.enabled],
            key=lambda s: s.order,
        )

    def get_runnable_sections(self) -> List[SectionConfig]:
        """
        Returns sections that are both enabled and have prompt_status == 'active'.
        Sections with coming_soon or pending_review status are excluded even
        if enabled=True.
        """
        return sorted(
            [s for s in self.sections if s.is_runnable],
            key=lambda s: s.order,
        )

    def get_section(self, section_id: str) -> Optional[SectionConfig]:
        """Returns the SectionConfig for a given section_id, or None."""
        for s in self.sections:
            if s.section_id == section_id:
                return s
        return None

    def estimate_token_cost(self, model: str = "claude-sonnet-5") -> dict:
        """
        Returns a token cost estimate for all runnable sections.
        Base: 2000 input / 800 output per section.
        Depth multipliers: snapshot 0.4, standard 1.0, deep_dive 1.6.
        Output-length multipliers: brief 0.6, standard 1.0, extended 1.5.
        Output-length multiplier applies to output tokens only.
        """
        depth_multipliers = {"snapshot": 0.4, "standard": 1.0, "deep_dive": 1.6}
        output_length_multipliers = {"brief": 0.6, "standard": 1.0, "extended": 1.5}
        base_input, base_output = 2000, 800
        pricing = _PRICING.get(model, _DEFAULT_PRICING)
        per_section: Dict[str, dict] = {}
        total_input = total_output = 0
        for section in self.get_runnable_sections():
            depth_mult = depth_multipliers[section.depth]
            ol_mult = output_length_multipliers[section.output_length]
            inp = int(base_input * depth_mult)
            out = int(base_output * depth_mult * ol_mult)
            cost = round(
                (inp / 1_000_000 * pricing["input"])
                + (out / 1_000_000 * pricing["output"]),
                4,
            )
            per_section[section.section_id] = {"input": inp, "output": out, "cost_usd": cost}
            total_input += inp
            total_output += out
        estimated_cost = round(sum(v["cost_usd"] for v in per_section.values()), 4)
        return {
            "per_section": per_section,
            "total_input": total_input,
            "total_output": total_output,
            "total": total_input + total_output,
            "estimated_cost_usd": estimated_cost,
            "model": model,
        }

    def to_versioned_dict(self) -> dict:
        """
        Serializes to a dict with schema_version guaranteed at the top level.
        Does not mutate updated_at — call that explicitly before serializing
        if you want a fresh timestamp.
        """
        data = self.model_dump()
        return {"schema_version": self.schema_version, **{k: v for k, v in data.items() if k != "schema_version"}}
