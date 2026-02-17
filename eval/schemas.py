"""Pydantic schemas for the evaluation framework."""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime
from enum import Enum


class EvalAxis(str, Enum):
    FACTUAL_ACCURACY = "factual_accuracy"
    COMPLETENESS = "completeness"
    SOURCE_HIERARCHY = "source_hierarchy"
    ANALYTICAL_DEPTH = "analytical_depth"


class AxisScore(BaseModel):
    """Score for a single axis on a single section."""
    axis: EvalAxis
    score: int = Field(ge=1, le=5, description="1-5 score")
    justification: str = Field(description="2-3 sentence justification for the score")
    evidence: List[str] = Field(
        default_factory=list,
        description="Specific examples from the memo supporting this score"
    )
    suggestions: List[str] = Field(
        default_factory=list,
        description="Actionable improvements"
    )


class SectionEvaluation(BaseModel):
    """Complete evaluation of a single memo section."""
    section_name: str

    scores: Dict[str, AxisScore] = Field(
        description="Map of axis name -> AxisScore"
    )

    # Factual accuracy details
    hallucinated_claims: List[str] = Field(
        default_factory=list,
        description="Claims in the memo not found in any source document"
    )
    misattributed_citations: List[str] = Field(
        default_factory=list,
        description="Citations where source_file, page, or quote is wrong"
    )

    # Completeness details
    missing_information: List[str] = Field(
        default_factory=list,
        description="Key facts from source docs not captured in the memo"
    )
    null_fields_with_data: List[str] = Field(
        default_factory=list,
        description="Fields set to null/N/A when source docs contain relevant data"
    )

    # Source hierarchy details
    unresolved_conflicts: List[str] = Field(
        default_factory=list,
        description="Conflicts between source categories not flagged in discrepancies"
    )
    hierarchy_violations: List[str] = Field(
        default_factory=list,
        description="Cases where lower-priority source was used over higher-priority"
    )

    # Analytical depth details
    surface_only_fields: List[str] = Field(
        default_factory=list,
        description="Fields that merely restate source text without analysis"
    )
    strong_analysis_examples: List[str] = Field(
        default_factory=list,
        description="Fields demonstrating good analytical depth"
    )

    @property
    def section_average(self) -> float:
        """Average score across all axes for this section."""
        if not self.scores:
            return 0.0
        return sum(s.score for s in self.scores.values()) / len(self.scores)


class InformationInventoryItem(BaseModel):
    """A single fact or data point found in source documents."""
    fact: str = Field(description="The specific fact, figure, or claim")
    source_file: str
    source_category: str
    page_or_slide: Optional[int] = None
    relevant_sections: List[str] = Field(
        description="Which memo sections this fact is relevant to"
    )


class InformationInventory(BaseModel):
    """Pass 1 output: catalog of all key information in the source documents."""
    company_name: str
    total_documents: int
    total_facts_cataloged: int = 0

    facts_by_section: Dict[str, List[InformationInventoryItem]] = Field(
        default_factory=dict
    )

    source_conflicts: List[str] = Field(
        default_factory=list,
        description="Cases where different source categories disagree on the same topic"
    )


class CrossSectionInsights(BaseModel):
    """Pass 3 output: patterns across all sections."""
    overall_score: float = Field(ge=1.0, le=5.0)
    axis_averages: Dict[str, float] = Field(
        description="Average score per axis across all sections"
    )

    systemic_strengths: List[str] = Field(default_factory=list)
    systemic_weaknesses: List[str] = Field(default_factory=list)

    priority_improvements: List[str] = Field(
        default_factory=list,
        description="Top 5 highest-impact improvements"
    )

    prompt_suggestions: List[str] = Field(
        default_factory=list,
        description="Suggested changes to extraction prompts or RAG config"
    )


class EvaluationResult(BaseModel):
    """Complete evaluation of a generated memo."""
    # Metadata
    eval_id: str
    timestamp: datetime = Field(default_factory=datetime.now)
    company_name: str
    memo_path: str
    dataroom_path: str
    judge_model: str
    generator_model: str

    # Results
    information_inventory: InformationInventory
    section_evaluations: List[SectionEvaluation]
    cross_section: CrossSectionInsights

    # Summary scores
    overall_score: float = Field(ge=1.0, le=5.0)
    axis_scores: Dict[str, float] = Field(
        description="Aggregate score per axis"
    )
    section_scores: Dict[str, float] = Field(
        description="Aggregate score per section"
    )

    # Timing and cost
    total_duration_seconds: float = 0.0
    total_judge_calls: int = 0
    total_judge_tokens: int = 0
