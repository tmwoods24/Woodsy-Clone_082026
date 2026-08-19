"""
Pydantic schemas for VC Diligence Agent

Customized to match:
1. Generic Memo Template (8 sections + 5 M's framework)
2. mHUB Judge Criteria Definitions (scoring rubric)

Sections:
1. Executive Summary
2. Management Team
3. Market Opportunity
4. Business Model
   4a. Product & Technology
   4b. Go-To-Market Strategy
5. Traction & Momentum
   5a. Competitive Landscape & Differentiation
6. Moat & Defensibility
7. Risks & Open Questions
8. Investment/Program Fit (Optional)
"""

import re
from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Literal
from datetime import date
from enum import Enum


# =============================================================================
# DOCUMENT INGESTION SCHEMAS
# =============================================================================

class DocumentType(str, Enum):
    PDF = "pdf"
    PPTX = "pptx"
    DOCX = "docx"
    XLSX = "xlsx"
    WEB = "web"
    PATENT = "patent"
    TRANSCRIPT = "transcript"


class SourceCategory(str, Enum):
    """
    Source category for ground truth hierarchy.
    Higher priority sources override lower priority when facts conflict.

    Priority order (highest to lowest):
    1. DILIGENCE_RESEARCH - Your team's independent research/verification
    2. THIRD_PARTY - External reports, analyst research, industry data
    3. CUSTOMER_REFERENCE - Customer interviews, reference calls
    4. COMPANY_PROVIDED - Pitch deck, data room docs from the company
    5. WEB_RESEARCH - General web scraping, news articles
    """
    DILIGENCE_RESEARCH = "diligence_research"  # Priority 1 (highest)
    THIRD_PARTY = "third_party"                 # Priority 2
    CUSTOMER_REFERENCE = "customer_reference"   # Priority 3
    COMPANY_PROVIDED = "company_provided"       # Priority 4
    WEB_RESEARCH = "web_research"               # Priority 5 (lowest)


# Priority mapping for conflict resolution
SOURCE_PRIORITY = {
    SourceCategory.DILIGENCE_RESEARCH: 1,
    SourceCategory.THIRD_PARTY: 2,
    SourceCategory.CUSTOMER_REFERENCE: 3,
    SourceCategory.COMPANY_PROVIDED: 4,
    SourceCategory.WEB_RESEARCH: 5,
}


class DocumentChunk(BaseModel):
    """A chunk of content from a source document."""
    source_file: str = Field(description="Original filename")
    source_type: DocumentType
    source_category: SourceCategory = Field(
        default=SourceCategory.COMPANY_PROVIDED,
        description="Category for ground truth hierarchy - diligence research overrides company claims"
    )
    page_or_slide: Optional[int] = Field(default=None)
    section_title: Optional[str] = Field(default=None)
    content: str = Field(description="Text content of this chunk")
    tables: List[dict] = Field(default_factory=list)
    metadata: dict = Field(default_factory=dict)
    chunk_id: Optional[str] = Field(default=None)
    embedding: Optional[List[float]] = Field(default=None)

    @field_validator("content", "section_title", mode="before")
    @classmethod
    def _strip_lone_surrogates(cls, v):
        """
        Broken PDF font/CMap encodings can make pypdf (and similar extractors)
        emit unpaired UTF-16 surrogate codepoints. These can't be encoded as
        UTF-8, which crashes both the outbound LLM request and later file
        writes — strip them at ingestion, before any parser's output reaches
        a prompt.
        """
        if isinstance(v, str):
            return re.sub(r"[\ud800-\udfff]", "", v)
        return v

    @property
    def priority(self) -> int:
        """Return priority score (lower = higher priority)."""
        return SOURCE_PRIORITY.get(self.source_category, 5)


class Citation(BaseModel):
    """Links a claim back to source material."""
    source_file: str
    page_or_slide: Optional[int] = None
    quote: str = Field(description="Direct quote or paraphrase from source")
    source_category: SourceCategory = Field(
        default=SourceCategory.COMPANY_PROVIDED,
        description="Whether this came from diligence research vs company materials"
    )
    confidence: float = Field(ge=0, le=1, default=0.8)

    @property
    def is_verified(self) -> bool:
        """True if this citation comes from diligence research or third-party verification."""
        return self.source_category in [
            SourceCategory.DILIGENCE_RESEARCH,
            SourceCategory.THIRD_PARTY
        ]


# =============================================================================
# SECTION 1: EXECUTIVE SUMMARY
# =============================================================================

class FiveMsSummary(BaseModel):
    """The 5 M's framework summary for IC-ready snapshot."""
    management_team: str = Field(description="1-2 sentence summary of team strength")
    market_size: str = Field(description="1-2 sentence summary of market opportunity")
    model: str = Field(description="1-2 sentence summary of business model")
    momentum: str = Field(description="1-2 sentence summary of traction/progress")
    moat: str = Field(description="1-2 sentence summary of defensibility")


class ExecutiveSummary(BaseModel):
    """
    Section 1: Executive Summary
    Purpose: One-page IC-ready snapshot of the company.
    """
    one_liner: str = Field(description="What does the company do, in one clear sentence?")
    problem_and_urgency: str = Field(description="What problem does it solve and why is it urgent/valuable?")
    unique_insight: str = Field(description="What is the unique insight or technical wedge?")
    traction_summary: str = Field(description="What concrete traction or validation already exists?")
    why_now: str = Field(description="Why is now the right time for this company?")
    five_ms: FiveMsSummary = Field(description="Summary across the 5 M's")
    thesis_alignment: Optional[str] = Field(default=None, description="Alignment with fund/accelerator thesis")
    citations: List[Citation] = Field(default_factory=list)


# =============================================================================
# SECTION 2: MANAGEMENT TEAM
# =============================================================================

class Founder(BaseModel):
    """Individual founder or key team member."""
    name: str
    title: str
    background: str = Field(description="Education, prior companies, relevant experience")
    domain_credibility: Optional[str] = Field(default=None, description="Why they're credible in this domain")
    linkedin_url: Optional[str] = None
    full_time: bool = Field(default=True, description="Is this person full-time committed?")


class ManagementTeam(BaseModel):
    """
    Section 2: Management Team
    Purpose: Determine whether this group can execute the vision.

    mHUB Criteria: Experience, Execution Focus, Committed, Coachability
    """
    founders: List[Founder] = Field(default_factory=list)

    # Core assessment questions
    domain_credibility: str = Field(description="Do the founders have domain credibility?")
    startup_experience: str = Field(description="Do they have startup or scaling experience?")
    skill_balance: str = Field(description="Is there balanced technical + commercial skill set?")
    team_gaps: List[str] = Field(default_factory=list, description="What obvious gaps exist?")
    coachability: str = Field(description="Are they coachable? Evidence of incorporating feedback")
    advisor_quality: Optional[str] = Field(default=None, description="Do they attract high-quality advisors?")

    # mHUB specific
    execution_track_record: Optional[str] = Field(default=None, description="History of execution and drive to scale")
    commitment_level: str = Field(description="Full-time vs part-time; commitment to solving the problem")

    # Sub-structure elements
    role_fit_assessment: Optional[str] = Field(default=None, description="Role fit vs company needs")
    story_mission_alignment: Optional[str] = Field(default=None, description="Founder story & mission alignment")

    summary: str = Field(description="Overall team assessment")
    discrepancies: List[str] = Field(default_factory=list, description="Contradictions between company-provided materials and diligence research/third-party sources. State both claims with their sources.")
    citations: List[Citation] = Field(default_factory=list)


# =============================================================================
# SECTION 3: MARKET OPPORTUNITY
# =============================================================================

class MarketSizing(BaseModel):
    """TAM/SAM/SOM with realism checks."""
    tam: Optional[str] = Field(default=None, description="Total Addressable Market — include the dollar figure even if it is a range (e.g. '$9B', '$5B-$10B'). If the company's stated TAM differs from diligence research, note both.")
    sam: Optional[str] = Field(default=None, description="Serviceable Addressable Market — the realistic slice the company can target. Include ranges if given (e.g. '$500M-$1.5B globally, $150M-$450M NA'). Extract from analytical estimates and bottoms-up calculations, not just explicitly labeled 'SAM' text.")
    som: Optional[str] = Field(default=None, description="Serviceable Obtainable Market — what the company can realistically capture in 2-3 years. Include scenario-based estimates (e.g. '$3-8M/year'). Extract from bottoms-up models even if not explicitly labeled 'SOM'.")
    sizing_methodology: Optional[str] = Field(default=None, description="Bottom-up logic used to arrive at TAM/SAM/SOM figures")
    realism_check: Optional[str] = Field(default=None, description="Sanity check — are the company's market claims overstated vs. independent data? Note discrepancies.")


class MarketOpportunity(BaseModel):
    """
    Section 3: Market Opportunity
    Purpose: Establish that a real, large, and reachable market exists.

    mHUB Criteria: Market Size, Sales Strategy, Funding Requirements
    """
    # Core questions
    customer_pain: str = Field(description="What customer pain exists and how severe is it?")
    ideal_customer_profile: str = Field(description="Who is the initial ideal customer profile (ICP)?")
    wedge_market: str = Field(description="What is the credible wedge market to enter first?")
    market_sizing: MarketSizing
    macro_tailwinds: Optional[str] = Field(default=None, description="What macro or regulatory tailwinds exist?")
    spending_timeline: Optional[str] = Field(default=None, description="Why spending likely in next 2-5 years?")

    # What checks out (validated points)
    external_validations: List[str] = Field(default_factory=list, description="Points independently verified")

    # Strategic considerations (red flags)
    adoption_friction: Optional[str] = Field(default=None, description="Barriers to adoption")
    sales_cycle_reality: Optional[str] = Field(default=None, description="Expected sales cycle length and complexity")
    timing_risk: Optional[str] = Field(default=None, description="Risk of being too early or too late")
    policy_dependency: Optional[str] = Field(default=None, description="Policy or macro dependencies")
    near_vs_long_term: Optional[str] = Field(default=None, description="Near-term vs long-term opportunity split")

    summary: str
    discrepancies: List[str] = Field(default_factory=list, description="Contradictions between company-provided materials and diligence research/third-party sources. State both claims with their sources.")
    citations: List[Citation] = Field(default_factory=list)


# =============================================================================
# SECTION 4: BUSINESS MODEL
# =============================================================================

class RevenueModel(str, Enum):
    """Types of revenue models (especially relevant for hardtech)."""
    HARDWARE = "hardware"
    SAAS = "saas"
    CONSUMABLES = "consumables"
    LICENSING = "licensing"
    SERVICES = "services"
    HYBRID = "hybrid"


class BusinessModel(BaseModel):
    """
    Section 4: Business Model
    Purpose: Show how this becomes a real company, not just a cool demo.

    mHUB Criteria: Business Plan, Financial Acumen
    """
    # Core questions
    how_make_money: str = Field(description="How does the company make money?")
    who_pays: str = Field(description="Who pays and for what?")
    revenue_type: RevenueModel = Field(description="Revenue model type")
    recurring_vs_onetime: str = Field(description="Is revenue recurring or one-time?")
    gross_margin_profile: Optional[str] = Field(default=None, description="Plausible gross margin")
    major_cost_drivers: List[str] = Field(default_factory=list, description="Major cost drivers")
    capital_intensity: Optional[str] = Field(default=None, description="How capital-intensive is growth?")

    # Sub-structure
    pricing_logic: Optional[str] = Field(default=None, description="How is pricing determined?")
    working_capital_needs: Optional[str] = Field(default=None, description="Working capital requirements")
    unit_economics_narrative: Optional[str] = Field(default=None, description="Long-term unit economics story")

    summary: str
    discrepancies: List[str] = Field(default_factory=list, description="Contradictions between company-provided materials and diligence research/third-party sources. State both claims with their sources.")
    citations: List[Citation] = Field(default_factory=list)


# =============================================================================
# SECTION 4A: PRODUCT & TECHNOLOGY
# =============================================================================

class TechnologyReadinessLevel(str, Enum):
    """TRL scale for hardtech companies."""
    TRL1_BASIC_RESEARCH = "TRL1"
    TRL2_CONCEPT = "TRL2"
    TRL3_PROOF_OF_CONCEPT = "TRL3"
    TRL4_LAB_VALIDATION = "TRL4"
    TRL5_RELEVANT_ENVIRONMENT = "TRL5"
    TRL6_PROTOTYPE_DEMO = "TRL6"
    TRL7_OPERATIONAL_DEMO = "TRL7"
    TRL8_SYSTEM_COMPLETE = "TRL8"
    TRL9_PRODUCTION = "TRL9"


class ProductTechnology(BaseModel):
    """
    Section 4a: Product & Technology
    Purpose: Show the solution actually works and is meaningfully differentiated.

    mHUB Criteria: Relevance of Problem, Novel Solution, Manufacturable Solution, Value/Impact
    """
    # Core questions
    product_description: str = Field(description="What exactly is the product?")
    technical_breakthrough: str = Field(description="What technical breakthrough or insight enables it?")
    maturity_level: Optional[TechnologyReadinessLevel] = Field(default=None, description="TRL / readiness level")
    proof_it_works: str = Field(description="What proof exists that it works?")
    performance_claims: List[str] = Field(default_factory=list, description="Performance advantages claimed")
    still_unproven: List[str] = Field(default_factory=list, description="What is still unproven?")

    # mHUB specific
    problem_relevance: str = Field(description="How relevant/painful is the problem today and coming years?")
    solution_novelty: str = Field(description="How unique is the solution and how clearly does it solve the pain?")
    manufacturability: str = Field(description="How achievable is it to manufacture or implement?")
    solution_impact: str = Field(description="How much potential impact/value on the problem?")

    # Sub-structure elements
    architecture_overview: Optional[str] = Field(default=None, description="Hardware, software, materials, process")
    test_results: Optional[str] = Field(default=None, description="Early test results")
    scale_up_challenges: List[str] = Field(default_factory=list, description="Challenges to scale up")
    technical_risks: List[str] = Field(default_factory=list, description="Known technical risks")

    summary: str
    discrepancies: List[str] = Field(default_factory=list, description="Contradictions between company-provided materials and diligence research/third-party sources. State both claims with their sources.")
    citations: List[Citation] = Field(default_factory=list)


# =============================================================================
# SECTION 4B: GO-TO-MARKET STRATEGY
# =============================================================================

class GTMStrategy(BaseModel):
    """
    Section 4b: Go-To-Market Strategy
    Purpose: Prove the team can actually sell this.

    mHUB Criteria: Sales Strategy
    """
    # Core questions
    first_buyer: str = Field(description="Who is the first buyer and why them?")
    how_get_in_door: str = Field(description="How does the company get in the door?")
    channel_strategy: str = Field(description="Direct sales vs partners vs OEMs?")
    sales_cycle_length: Optional[str] = Field(default=None, description="Expected sales cycle length")
    proof_points_needed: List[str] = Field(default_factory=list, description="What proof points unlock next stage?")
    gating_requirements: List[str] = Field(default_factory=list, description="Certifications, approvals, integrations gating adoption")

    # Sub-structure elements
    icp_definition: Optional[str] = Field(default=None, description="Ideal Customer Profile definition")
    pilot_to_scale_sequence: Optional[str] = Field(default=None, description="Pilot → production → scale sequence")
    regulatory_dependencies: List[str] = Field(default_factory=list, description="Regulatory dependencies")
    geographic_focus: Optional[str] = Field(default=None, description="Geographic focus")
    strategic_partnerships: List[str] = Field(default_factory=list, description="Strategic partnerships")

    summary: str
    discrepancies: List[str] = Field(default_factory=list, description="Contradictions between company-provided materials and diligence research/third-party sources. State both claims with their sources.")
    citations: List[Citation] = Field(default_factory=list)


# =============================================================================
# SECTION 5: TRACTION & MOMENTUM
# =============================================================================

class TractionMomentum(BaseModel):
    """
    Section 5: Traction & Momentum
    Purpose: Show evidence of real-world pull.
    """
    # Core questions
    accomplishments: str = Field(description="What has the team actually accomplished?")
    customers_pilots_revenue: Optional[str] = Field(default=None, description="Any customers, pilots, revenue, LOIs?")
    third_party_validation: Optional[str] = Field(default=None, description="Any third-party validation?")
    awards_grants: List[str] = Field(default_factory=list, description="Awards or grants received")
    progress_velocity: Optional[str] = Field(default=None, description="How fast is progress happening?")

    # Milestone categories
    technical_milestones: List[str] = Field(default_factory=list)
    commercial_milestones: List[str] = Field(default_factory=list)
    revenue_or_contracts: Optional[str] = Field(default=None)
    pilots_deployments: List[str] = Field(default_factory=list)
    fundraising_history: List[str] = Field(default_factory=list)

    summary: str
    discrepancies: List[str] = Field(default_factory=list, description="Contradictions between company-provided materials and diligence research/third-party sources. State both claims with their sources.")
    citations: List[Citation] = Field(default_factory=list)


# =============================================================================
# SECTION 5A: COMPETITIVE LANDSCAPE & DIFFERENTIATION
# =============================================================================

class Competitor(BaseModel):
    """A competitor or alternative solution."""
    name: str
    type: Literal["incumbent", "startup", "substitute"] = Field(description="Type of competitor")
    description: str
    funding_raised: Optional[str] = None
    differentiation: str = Field(description="How target company differs from this competitor")


class CompetitiveLandscape(BaseModel):
    """
    Section 5a: Competitive Landscape & Differentiation
    Purpose: Prove this is not a commodity or easily copied.
    """
    # Core questions
    real_competitors: List[Competitor] = Field(default_factory=list)
    how_customers_solve_today: str = Field(description="How do customers solve this problem today?")
    why_meaningfully_better: str = Field(description="Why is this solution meaningfully better?")
    differentiation_type: str = Field(description="Is differentiation technical, economic, or distributional?")
    advantage_duration: Optional[str] = Field(default=None, description="How long will the advantage last?")

    # Sub-structure
    comparison_logic: Optional[str] = Field(default=None, description="Cost, performance, ease of adoption comparison")
    strategic_positioning: Optional[str] = Field(default=None, description="Strategic positioning narrative")

    summary: str
    discrepancies: List[str] = Field(default_factory=list, description="Contradictions between company-provided materials and diligence research/third-party sources. State both claims with their sources.")
    citations: List[Citation] = Field(default_factory=list)


# =============================================================================
# SECTION 6: MOAT & DEFENSIBILITY
# =============================================================================

class MoatDefensibility(BaseModel):
    """
    Section 6: Moat & Defensibility
    Purpose: Assess long-term value capture.
    """
    # Core questions
    copy_prevention: str = Field(description="What prevents competitors from copying this?")
    ip_vs_headstart: str = Field(description="Is there real IP or just a head start?")
    switching_costs: Optional[str] = Field(default=None, description="Are there switching costs?")
    regulatory_data_lockin: Optional[str] = Field(default=None, description="Regulatory or data lock-in?")
    moat_strength_trajectory: str = Field(description="What defensibility exists today vs. what is expected over time? State current IP filings, regulatory approvals, data assets, and planned milestones.")

    # Sub-structure elements
    ip_position: Optional[str] = Field(default=None, description="Patents, trade secrets")
    process_advantage: Optional[str] = Field(default=None, description="Manufacturing or process advantage")
    regulatory_barriers: Optional[str] = Field(default=None, description="Regulatory barriers to entry")
    data_workflow_lockin: Optional[str] = Field(default=None, description="Data or workflow lock-in")
    moat_realism: Optional[str] = Field(default=None, description="What moat claims are currently substantiated vs. aspirational? List what exists today (e.g. patents filed, trade secrets documented) vs. what is planned.")

    summary: str
    discrepancies: List[str] = Field(default_factory=list, description="Contradictions between company-provided materials and diligence research/third-party sources. State both claims with their sources.")
    citations: List[Citation] = Field(default_factory=list)


# =============================================================================
# SECTION 7: RISKS & OPEN QUESTIONS
# =============================================================================

class RiskCategory(str, Enum):
    TECHNICAL = "technical"
    MARKET_ADOPTION = "market_adoption"
    SALES_CYCLE = "sales_cycle"
    REGULATORY_POLICY = "regulatory_policy"
    CAPITAL_INTENSITY = "capital_intensity"
    TEAM_GAPS = "team_gaps"
    COMPETITIVE = "competitive"
    EXECUTION = "execution"
    OTHER = "other"


class Risk(BaseModel):
    """A key risk identified during diligence."""
    category: RiskCategory
    description: str
    mitigation: Optional[str] = Field(default=None, description="Potential mitigation if any")
    citations: List[Citation] = Field(default_factory=list)


class RisksOpenQuestions(BaseModel):
    """
    Section 7: Risks & Open Questions
    Purpose: Be intellectually honest about what could go wrong.

    mHUB Criteria: Risk Management
    """
    # Core questions
    what_could_kill: str = Field(description="What could kill this company?")
    unproven_assumptions: List[str] = Field(default_factory=list, description="What assumptions are unproven?")
    fragile_timelines: List[str] = Field(default_factory=list, description="What timelines are fragile?")
    execution_bottlenecks: List[str] = Field(default_factory=list, description="What execution bottlenecks exist?")
    external_dependencies: List[str] = Field(default_factory=list, description="What external dependencies matter?")

    # Categorized risks
    risks: List[Risk] = Field(default_factory=list)

    # Open questions for founders
    questions_for_founders: List[str] = Field(default_factory=list, description="Questions to ask in follow-up")

    summary: str
    citations: List[Citation] = Field(default_factory=list)


# =============================================================================
# SECTION 8: INVESTMENT/PROGRAM FIT (OPTIONAL)
# =============================================================================

class CorporateStructure(BaseModel):
    """
    Corporate structure assessment (from mHUB criteria).
    """
    equity_raised: Optional[str] = Field(default=None, description="Amount of equity raised to date")
    equity_structure: Optional[str] = Field(default=None, description="Distribution of ownership")
    future_fundraising_strategy: Optional[str] = Field(default=None, description="Strategy for future raises")
    board_of_directors: Optional[str] = Field(default=None, description="Board expertise and involvement")
    citations: List[Citation] = Field(default_factory=list)


class InvestmentFit(BaseModel):
    """
    Section 8: Investment or Program Fit (Optional)
    Purpose: Tie the opportunity back to your mandate.

    mHUB Criteria: Funding Requirements, Equity Structure, Board
    """
    capital_use_rationale: str = Field(description="What would the capital/platform be used for?")
    unique_value_add: Optional[str] = Field(default=None, description="What could we uniquely help with?")

    # Deal specifics
    raise_amount: Optional[str] = Field(default=None)
    funding_requirements_clarity: Optional[str] = Field(default=None, description="Team's understanding of funding needs")
    use_of_funds: Optional[str] = Field(default=None)

    corporate_structure: Optional[CorporateStructure] = None

    citations: List[Citation] = Field(default_factory=list)


# =============================================================================
# UNIT ECONOMICS
# =============================================================================

class UnitEconomics(BaseModel):
    """
    Unit Economics
    Purpose: Assess per-unit profitability and the scalability of the business model.
    """
    revenue_per_unit: Optional[str] = Field(default=None, description="Average revenue per customer/unit/transaction")
    cogs_per_unit: Optional[str] = Field(default=None, description="Cost of goods sold per unit")
    gross_margin_pct: Optional[str] = Field(default=None, description="Gross margin percentage")
    cac: Optional[str] = Field(default=None, description="Customer acquisition cost with methodology note")
    ltv: Optional[str] = Field(default=None, description="Customer lifetime value with methodology note")
    ltv_cac_ratio: Optional[str] = Field(default=None, description="Calculated ratio and whether it is healthy for this business type")
    payback_period_months: Optional[str] = Field(default=None, description="Months to recover CAC")
    contribution_margin: Optional[str] = Field(default=None, description="Per-unit contribution after variable costs")
    burn_per_new_customer: Optional[str] = Field(default=None, description="Fully-loaded cost to acquire and onboard one customer")
    at_scale_margin_thesis: Optional[str] = Field(default=None, description="What the unit economics look like at scale (narrative)")
    current_cohort_data: Optional[str] = Field(default=None, description="What cohort data exists, if any")
    unit_economics_risk: Optional[str] = Field(default=None, description="Key risks to the unit economics model")
    summary: str
    discrepancies: List[str] = Field(default_factory=list, description="Contradictions between company-provided materials and diligence research/third-party sources. State both claims with their sources.")
    citations: List[Citation] = Field(default_factory=list)


# =============================================================================
# AI MODEL ARCHITECTURE
# =============================================================================

class AiModelArchitecture(BaseModel):
    """
    AI Model Architecture
    Purpose: Evaluate the technical AI/ML foundation and defensibility of an AI product.
    """
    model_type: Optional[str] = Field(default=None, description="Foundation model, fine-tuned, proprietary, ensemble, RAG-based, etc.")
    training_data_description: Optional[str] = Field(default=None, description="What data was used, how sourced, proprietary vs public")
    training_data_defensibility: Optional[str] = Field(default=None, description="How defensible is the data advantage")
    model_performance_claims: Optional[str] = Field(default=None, description="Stated performance benchmarks with evidence quality")
    inference_cost_per_query: Optional[str] = Field(default=None, description="Cost to run one inference, and trajectory")
    inference_latency: Optional[str] = Field(default=None, description="Response time and whether it meets use case requirements")
    compute_dependency: Optional[str] = Field(default=None, description="GPU/cloud dependency, vendor concentration risk")
    fine_tuning_approach: Optional[str] = Field(default=None, description="How the model is customized for the use case")
    hallucination_mitigation: Optional[str] = Field(default=None, description="What guardrails exist")
    model_improvement_flywheel: Optional[str] = Field(default=None, description="How the model gets better over time with usage")
    build_vs_buy_logic: Optional[str] = Field(default=None, description="Why build proprietary vs use existing foundation models")
    technical_moat_assessment: Optional[str] = Field(default=None, description="Where the defensibility actually lives (data, fine-tuning, infra, etc.)")
    open_source_risk: Optional[str] = Field(default=None, description="Exposure to open-source models commoditizing the approach")
    summary: str
    discrepancies: List[str] = Field(default_factory=list, description="Contradictions between company-provided materials and diligence research/third-party sources. State both claims with their sources.")
    citations: List[Citation] = Field(default_factory=list)


# =============================================================================
# PRODUCT-LED GROWTH
# =============================================================================

class ProductLedGrowth(BaseModel):
    """
    Product-Led Growth
    Purpose: Evaluate the PLG motion and whether it can drive sustainable, capital-efficient growth.
    """
    plg_motion_description: Optional[str] = Field(default=None, description="How users discover, activate, and expand without sales")
    activation_rate: Optional[str] = Field(default=None, description="% of signups that reach the aha moment, what that moment is")
    time_to_value: Optional[str] = Field(default=None, description="How long from signup to first value realization")
    viral_coefficient: Optional[str] = Field(default=None, description="K-factor or equivalent, evidence for it")
    product_qualified_leads: Optional[str] = Field(default=None, description="How PQLs are defined and what the conversion rate is")
    expansion_revenue_mechanism: Optional[str] = Field(default=None, description="How users naturally expand usage and spend")
    free_to_paid_conversion: Optional[str] = Field(default=None, description="Conversion rate and what triggers the upgrade")
    self_serve_vs_assisted: Optional[str] = Field(default=None, description="What portion of revenue is fully self-serve vs sales-assisted")
    bottoms_up_adoption_evidence: Optional[str] = Field(default=None, description="Evidence of organic adoption within organizations")
    champion_to_enterprise_path: Optional[str] = Field(default=None, description="How individual/team adoption converts to enterprise contracts")
    nrr_from_plg: Optional[str] = Field(default=None, description="Net revenue retention driven by PLG motion")
    plg_limiting_factors: Optional[str] = Field(default=None, description="What constrains the PLG flywheel (product complexity, compliance requirements, etc.)")
    summary: str
    discrepancies: List[str] = Field(default_factory=list, description="Contradictions between company-provided materials and diligence research/third-party sources. State both claims with their sources.")
    citations: List[Citation] = Field(default_factory=list)


# =============================================================================
# SAAS METRICS
# =============================================================================

class SaasMetrics(BaseModel):
    """
    SaaS Metrics
    Purpose: Evaluate SaaS business health through unit-level financial and operational KPIs.
    """
    arr: Optional[str] = Field(default=None, description="Annual recurring revenue, current and growth rate")
    mrr: Optional[str] = Field(default=None, description="Monthly recurring revenue with month-over-month trajectory")
    arr_growth_rate_yoy: Optional[str] = Field(default=None, description="Year-over-year growth rate")
    net_revenue_retention: Optional[str] = Field(default=None, description="NRR/NDR percentage and what drives it")
    gross_revenue_retention: Optional[str] = Field(default=None, description="Logo retention / churn rate")
    logo_churn_rate: Optional[str] = Field(default=None, description="Customer count churn")
    arpu: Optional[str] = Field(default=None, description="Average revenue per user/account, segmented if meaningful")
    acv: Optional[str] = Field(default=None, description="Average contract value")
    magic_number: Optional[str] = Field(default=None, description="Sales efficiency ratio (new ARR / S&M spend)")
    cac_payback_months: Optional[str] = Field(default=None, description="Months to payback CAC from gross margin")
    rule_of_40: Optional[str] = Field(default=None, description="Growth rate + FCF margin")
    pipeline_coverage: Optional[str] = Field(default=None, description="Sales pipeline vs ARR target")
    expansion_arr: Optional[str] = Field(default=None, description="ARR from upsell/cross-sell vs new logo")
    cohort_retention_shape: Optional[str] = Field(default=None, description="What the retention curve looks like over time")
    benchmarking_note: Optional[str] = Field(default=None, description="How these metrics compare to stage-appropriate benchmarks")
    summary: str
    discrepancies: List[str] = Field(default_factory=list, description="Contradictions between company-provided materials and diligence research/third-party sources. State both claims with their sources.")
    citations: List[Citation] = Field(default_factory=list)


# =============================================================================
# DEVELOPER ECOSYSTEM
# =============================================================================

class DeveloperEcosystem(BaseModel):
    """
    Developer Ecosystem
    Purpose: Assess the depth, health, and defensibility of a developer platform or API business.
    """
    api_design_quality: Optional[str] = Field(default=None, description="REST/GraphQL/SDK quality, documentation completeness, versioning")
    sdk_availability: Optional[str] = Field(default=None, description="Which languages/platforms have SDKs, maintenance status")
    developer_onboarding_time: Optional[str] = Field(default=None, description="Time from signup to first successful API call or integration")
    api_call_volume: Optional[str] = Field(default=None, description="Current volume and growth trajectory")
    integration_depth: Optional[str] = Field(default=None, description="How deeply integrated are developers (shallow API calls vs deep workflow dependency)")
    marketplace_or_app_store: Optional[str] = Field(default=None, description="Whether a third-party app ecosystem exists")
    community_size_and_health: Optional[str] = Field(default=None, description="GitHub stars, Discord/Slack members, Stack Overflow activity, contribution rate")
    developer_nps: Optional[str] = Field(default=None, description="Developer satisfaction signal if available")
    documentation_quality: Optional[str] = Field(default=None, description="Completeness, accuracy, example coverage")
    rate_limiting_and_pricing: Optional[str] = Field(default=None, description="How API pricing works at scale, whether it is developer-friendly")
    enterprise_developer_adoption: Optional[str] = Field(default=None, description="Evidence of adoption within enterprise engineering orgs")
    competitive_developer_experience: Optional[str] = Field(default=None, description="How the DX compares to alternatives")
    ecosystem_lock_in: Optional[str] = Field(default=None, description="How locked in are developers once integrated")
    summary: str
    discrepancies: List[str] = Field(default_factory=list, description="Contradictions between company-provided materials and diligence research/third-party sources. State both claims with their sources.")
    citations: List[Citation] = Field(default_factory=list)


# =============================================================================
# PRODUCT & TECHNOLOGY — FOCUS-SPECIFIC VARIANTS
# =============================================================================

class ProductTechnologySaaS(BaseModel):
    """
    Product & Technology (SaaS)
    Purpose: Assess the software product's architecture, differentiation, and scalability.
    Use for software/SaaS companies. For hardware/hardtech companies, use ProductTechnology.
    """
    product_description: str = Field(description="What the software does")
    technical_architecture: Optional[str] = Field(default=None, description="Stack overview, build vs buy decisions, infra approach")
    product_differentiation: Optional[str] = Field(default=None, description="What is genuinely novel vs table stakes")
    feature_completeness: Optional[str] = Field(default=None, description="How complete is the product for the target ICP today")
    technical_debt_assessment: Optional[str] = Field(default=None, description="Known technical debt and how it affects velocity")
    scalability_architecture: Optional[str] = Field(default=None, description="How the system scales with load")
    security_and_compliance_posture: Optional[str] = Field(default=None, description="SOC2, GDPR, HIPAA status as relevant")
    integration_ecosystem: Optional[str] = Field(default=None, description="What the product integrates with natively")
    product_velocity: Optional[str] = Field(default=None, description="Shipping cadence, engineering team size relative to product scope")
    api_and_platform_potential: Optional[str] = Field(default=None, description="Whether the product can become a platform")
    performance_benchmarks: Optional[str] = Field(default=None, description="Relevant performance claims with evidence")
    still_unproven: List[str] = Field(default_factory=list, description="What is still unproven in the product")
    summary: str
    discrepancies: List[str] = Field(default_factory=list, description="Contradictions between company-provided materials and diligence research/third-party sources. State both claims with their sources.")
    citations: List[Citation] = Field(default_factory=list)


class ProductTechnologyAI(BaseModel):
    """
    Product & Technology (AI/ML)
    Purpose: Assess the AI product's technical foundation, accuracy, and defensibility.
    Use for AI/ML companies. For hardware/hardtech companies, use ProductTechnology.
    """
    product_description: str = Field(description="What the AI product does")
    ai_core_capability: Optional[str] = Field(default=None, description="What the AI actually does in the product")
    model_approach: Optional[str] = Field(default=None, description="Model type, training approach, and architecture summary")
    training_data_advantage: Optional[str] = Field(default=None, description="Whether there is a proprietary data advantage")
    accuracy_and_reliability: Optional[str] = Field(default=None, description="How accurate/reliable is the AI output for the use case")
    human_in_the_loop: Optional[str] = Field(default=None, description="Where humans are in the workflow and why")
    output_validation: Optional[str] = Field(default=None, description="How wrong outputs are caught and handled")
    improvement_trajectory: Optional[str] = Field(default=None, description="How the product gets better over time")
    technical_architecture: Optional[str] = Field(default=None, description="Underlying stack and infra")
    scalability_and_inference_cost: Optional[str] = Field(default=None, description="Cost to serve at scale")
    security_and_compliance_posture: Optional[str] = Field(default=None, description="SOC2, GDPR, HIPAA, and AI-specific compliance status")
    competitive_technical_differentiation: Optional[str] = Field(default=None, description="What competitors cannot easily replicate")
    still_unproven: List[str] = Field(default_factory=list, description="What is still unproven in the product")
    summary: str
    discrepancies: List[str] = Field(default_factory=list, description="Contradictions between company-provided materials and diligence research/third-party sources. State both claims with their sources.")
    citations: List[Citation] = Field(default_factory=list)


# =============================================================================
# BUSINESS MODEL — FOCUS-SPECIFIC VARIANTS
# =============================================================================

class BusinessModelSaaS(BaseModel):
    """
    Business Model (SaaS)
    Purpose: Assess SaaS revenue architecture, margin structure, and path to profitability.
    Use for software/SaaS companies. For hardware/hardtech companies, use BusinessModel.
    """
    revenue_model_type: Literal["usage_based", "seat_based", "tiered", "flat_rate", "hybrid", "marketplace_take_rate"] = Field(description="SaaS revenue model type")
    arr_or_mrr: Optional[str] = Field(default=None, description="Current ARR/MRR")
    pricing_structure: Optional[str] = Field(default=None, description="How pricing tiers work")
    average_contract_value: Optional[str] = Field(default=None, description="ACV and whether skewing enterprise vs SMB")
    gross_margin_pct: Optional[str] = Field(default=None, description="SaaS gross margin")
    hosting_and_infra_costs: Optional[str] = Field(default=None, description="COGS breakdown for SaaS")
    customer_success_costs: Optional[str] = Field(default=None, description="CS/support cost as % of revenue")
    revenue_expansion_mechanism: Optional[str] = Field(default=None, description="How existing customers grow spend")
    contraction_and_churn_risk: Optional[str] = Field(default=None, description="What causes downgrades and churn")
    billing_and_collections: Optional[str] = Field(default=None, description="Annual vs monthly, payment terms, collections risk")
    freemium_or_free_trial: Optional[str] = Field(default=None, description="Whether free tier exists and conversion economics")
    capital_intensity: Optional[str] = Field(default=None, description="Low for pure SaaS unless heavy infra")
    path_to_profitability: Optional[str] = Field(default=None, description="At what ARR/scale does this become profitable")
    summary: str
    discrepancies: List[str] = Field(default_factory=list, description="Contradictions between company-provided materials and diligence research/third-party sources. State both claims with their sources.")
    citations: List[Citation] = Field(default_factory=list)


class BusinessModelAI(BaseModel):
    """
    Business Model (AI/ML)
    Purpose: Assess AI revenue architecture including compute cost dynamics and commoditization risk.
    Use for AI/ML companies. For hardware/hardtech companies, use BusinessModel.
    """
    revenue_model_type: Literal["api_usage", "seat_based", "outcome_based", "saas_plus_services", "licensing", "hybrid"] = Field(description="AI revenue model type")
    usage_based_economics: Optional[str] = Field(default=None, description="How usage pricing works and unit economics per API call or inference")
    gross_margin_pct: Optional[str] = Field(default=None, description="AI gross margins, often lower due to compute costs")
    compute_cost_as_pct_revenue: Optional[str] = Field(default=None, description="GPU/inference costs as % of revenue, trajectory")
    model_improvement_cost: Optional[str] = Field(default=None, description="Ongoing training and fine-tuning cost")
    pricing_power_vs_commoditization: Optional[str] = Field(default=None, description="Risk that AI pricing compresses as models commoditize")
    services_dependency: Optional[str] = Field(default=None, description="How much revenue requires human services layer")
    enterprise_vs_api_mix: Optional[str] = Field(default=None, description="Breakdown of enterprise contracts vs developer API usage")
    expansion_mechanism: Optional[str] = Field(default=None, description="How existing customers grow spend")
    path_to_profitability: Optional[str] = Field(default=None, description="At what scale and after what cost reductions does this become profitable")
    summary: str
    discrepancies: List[str] = Field(default_factory=list, description="Contradictions between company-provided materials and diligence research/third-party sources. State both claims with their sources.")
    citations: List[Citation] = Field(default_factory=list)


# =============================================================================
# GO-TO-MARKET STRATEGY — FOCUS-SPECIFIC VARIANTS
# =============================================================================

class GTMStrategySaaS(BaseModel):
    """
    Go-To-Market Strategy (SaaS)
    Purpose: Assess SaaS sales motion, expansion playbook, and go-to-market efficiency.
    Use for software/SaaS companies. For hardware/hardtech companies, use GTMStrategy.
    """
    sales_motion: Literal["self_serve", "inside_sales", "field_sales", "channel", "plg_assisted", "hybrid"] = Field(description="Primary sales motion")
    icp_definition: Optional[str] = Field(default=None, description="Ideal customer profile with firmographic and behavioral detail")
    first_buyer: Optional[str] = Field(default=None, description="Who signs the check and why them first")
    sales_cycle_length: Optional[str] = Field(default=None, description="Typical days from first touch to close, by segment")
    acs_and_payback: Optional[str] = Field(default=None, description="Acquisition cost structure and payback")
    inbound_vs_outbound_mix: Optional[str] = Field(default=None, description="Lead source breakdown")
    product_led_component: Optional[str] = Field(default=None, description="Role of product in the sales motion")
    customer_success_model: Optional[str] = Field(default=None, description="How CS is structured, CSM ratio")
    expansion_playbook: Optional[str] = Field(default=None, description="How accounts grow after initial sale")
    channel_partnerships: Optional[str] = Field(default=None, description="Reseller, integration, or marketplace partnerships")
    marketing_strategy: Optional[str] = Field(default=None, description="Content, SEO, paid, events — what is working")
    competitive_displacement_approach: Optional[str] = Field(default=None, description="How they take customers from incumbents")
    enterprise_readiness: Optional[str] = Field(default=None, description="Security review, procurement process, MSA/DPA availability")
    summary: str
    discrepancies: List[str] = Field(default_factory=list, description="Contradictions between company-provided materials and diligence research/third-party sources. State both claims with their sources.")
    citations: List[Citation] = Field(default_factory=list)


class GTMStrategyAI(BaseModel):
    """
    Go-To-Market Strategy (AI/ML)
    Purpose: Assess AI product GTM including developer-first distribution and enterprise trust requirements.
    Use for AI/ML companies. For hardware/hardtech companies, use GTMStrategy.
    """
    sales_motion: Literal["self_serve", "inside_sales", "field_sales", "channel", "plg_assisted", "hybrid"] = Field(description="Primary sales motion")
    developer_vs_business_buyer: Optional[str] = Field(default=None, description="Who actually champions the purchase")
    bottoms_up_vs_topdown: Optional[str] = Field(default=None, description="Whether adoption starts with developers or executive buyers")
    api_first_distribution: Optional[str] = Field(default=None, description="How the API/developer channel works")
    proof_of_value_approach: Optional[str] = Field(default=None, description="How they demonstrate ROI before purchase (POCs, pilots, benchmarks)")
    integration_and_implementation: Optional[str] = Field(default=None, description="How complex is deployment, who does it")
    trust_and_explainability_sales_requirement: Optional[str] = Field(default=None, description="Whether buyers require explainability or audit trails")
    compliance_gating: Optional[str] = Field(default=None, description="Legal/compliance reviews that gate enterprise deals")
    partnership_with_foundation_model_providers: Optional[str] = Field(default=None, description="AWS/Azure/GCP marketplace, OpenAI plugins, etc.")
    icp_definition: Optional[str] = Field(default=None, description="Ideal customer profile with firmographic and behavioral detail")
    sales_cycle_length: Optional[str] = Field(default=None, description="Typical days from first touch to close, by segment")
    expansion_mechanism: Optional[str] = Field(default=None, description="How accounts grow after initial sale")
    competitive_displacement_approach: Optional[str] = Field(default=None, description="How they take customers from incumbents")
    summary: str
    discrepancies: List[str] = Field(default_factory=list, description="Contradictions between company-provided materials and diligence research/third-party sources. State both claims with their sources.")
    citations: List[Citation] = Field(default_factory=list)


# =============================================================================
# SYNTHESIS LAYER SCHEMAS
# =============================================================================

class CrossSectionIssue(BaseModel):
    """A contradiction or gap found by comparing sections side-by-side."""
    issue_type: Literal["contradiction", "gap", "tension"] = Field(
        description="contradiction = conflicting facts; gap = data in one section missing from another; tension = not a direct conflict but worth flagging"
    )
    sections_involved: List[str] = Field(description="Which memo sections are involved, e.g. ['Market Opportunity', 'Business Model']")
    description: str = Field(description="Plain-language explanation of the issue")
    recommendation: Optional[str] = Field(default=None, description="Suggested resolution or question to investigate")


class SynthesisOutput(BaseModel):
    """Output from the synthesis agent that runs after all 10 specialists."""
    # Rewritten exec summary with full context from all sections
    revised_executive_summary: ExecutiveSummary
    # Cross-section issues the synthesis agent found
    cross_section_issues: List[CrossSectionIssue] = Field(default_factory=list)
    # Fields that were null in specialist output but data exists elsewhere
    recovered_fields: List[str] = Field(default_factory=list, description="Human-readable list of fields that were filled from cross-section data, e.g. 'market_opportunity.market_sizing.sam recovered from business_model context'")
    # Improved founder questions informed by all sections
    additional_questions_for_founders: List[str] = Field(default_factory=list)
    # Overall coherence notes
    coherence_notes: Optional[str] = Field(default=None, description="Brief note on overall memo coherence and confidence level")


# =============================================================================
# SHORT FORM MEMO SCHEMA
# =============================================================================

class ShortFormSection(BaseModel):
    """A condensed section for the short form memo."""
    heading: str = Field(description="Section heading")
    content: str = Field(description="2-4 paragraph condensed narrative")


class ShortFormMemo(BaseModel):
    """5-page condensed investment memo for partner review.

    Organized around investment decision logic, not analyst domains.
    The LLM selects the highest-signal findings across all sections.
    """
    company_name: str
    date_prepared: date = Field(default_factory=date.today)

    # Section 1: Company snapshot (replaces exec summary)
    company_snapshot: str = Field(
        description="What the company does. Diligence mode: 2-3 paragraphs covering "
                    "the problem, the unique insight, and why now. IC decision mode: "
                    "~100 words describing the business only. No citations."
    )
    five_ms_summary: FiveMsSummary = Field(description="The 5 M's at a Glance, 1 sentence each")

    # Section 2: What makes this investable
    strengths: ShortFormSection = Field(
        description="The 3-5 most compelling findings from the full memo, "
                    "drawn from any section. Focus on what makes this investable."
    )

    # Section 3: What concerns us — diligence mode only. IC decision memos leave
    # this unset: a separate concerns list is redundant once Key Risks & Mitigants
    # (rendered from `next_steps` below) already covers accepted risks.
    concerns: Optional[ShortFormSection] = Field(
        default=None,
        description="Diligence mode only: the 3-5 most material concerns — risks, "
                    "discrepancies, unproven assumptions. Include cross-section issues "
                    "if material. Leave unset for IC decision memos."
    )

    # Section 4: Market & competitive position
    market_position: ShortFormSection = Field(
        description="Condensed market opportunity, competitive landscape, and moat assessment. "
                    "Include TAM/SAM/SOM figures and key competitors."
    )

    # Section 5: diligence mode — open questions & recommended next steps.
    # IC decision mode repurposes this field for "Key Risks & Mitigants" instead
    # (set heading accordingly; diligence is closed, so no founder questions).
    next_steps: ShortFormSection = Field(
        description="Diligence mode: top 5-7 questions for founders, recommended "
                    "diligence steps, and any gating items before investment decision. "
                    "IC decision mode: heading set to 'Key Risks & Mitigants', content "
                    "condenses the 3-5 most material risks with their mitigations."
    )

    # Overall investment signal
    investment_signal: str = Field(
        description="One sentence: overall investment signal "
                    "(e.g. 'Strong fundamentals with execution risk')"
    )


# =============================================================================
# MAIN INVESTMENT MEMO SCHEMA
# =============================================================================

class InvestmentMemo(BaseModel):
    """
    Complete investment memo matching the Generic Memo Template.

    Sections:
    1. Executive Summary
    2. Management Team
    3. Market Opportunity
    4. Business Model
       4a. Product & Technology
       4b. Go-To-Market Strategy
    5. Traction & Momentum
       5a. Competitive Landscape & Differentiation
    6. Moat & Defensibility
    7. Risks & Open Questions
    8. Investment/Program Fit (Optional)
    """
    # Header
    company_name: str
    website: Optional[str] = None
    sector: str
    stage: str
    location: Optional[str] = None
    date_prepared: date = Field(default_factory=date.today)
    prepared_by: str = Field(default="AI Diligence Agent")

    # Memo type — "diligence" (default, pre-investment) or "ic_decision"
    # (post-investment IC presentation memo). Drives prompt tone/section
    # framing in extract_full_memo() and title-page rendering in
    # format_memo_docx()/format_memo_markdown().
    memo_type: Literal["diligence", "ic_decision"] = "diligence"
    memo_writer: Optional[str] = None
    thesis_theme: Optional[str] = None
    amount_raising: Optional[str] = None
    recommendation_check_size: Optional[str] = None
    deal_context: Optional[str] = None

    # Sections
    executive_summary: ExecutiveSummary
    management_team: ManagementTeam
    market_opportunity: MarketOpportunity
    business_model: BusinessModel
    product_technology: ProductTechnology
    gtm_strategy: GTMStrategy
    traction_momentum: TractionMomentum
    competitive_landscape: CompetitiveLandscape
    moat_defensibility: MoatDefensibility
    risks_open_questions: RisksOpenQuestions
    investment_fit: Optional[InvestmentFit] = None

    # Team assessment (blank — for human analysts to fill in)
    team_recommendation: Optional[str] = Field(default=None, description="FOR TEAM USE: advance or hold")
    team_rationale: Optional[str] = Field(default=None, description="FOR TEAM USE: rationale for recommendation")

    # Synthesis layer (populated by Phase 2 synthesis agent)
    cross_section_issues: List[CrossSectionIssue] = Field(default_factory=list, description="Issues found by cross-referencing all sections")
    synthesis_notes: Optional[str] = Field(default=None, description="Coherence notes from synthesis agent")

    # Enrichment layer (populated by Step 2.5 enrichment providers)
    enrichment_data: Optional[dict] = Field(default=None, description="External enrichment results (Gemini, USPTO, SEC)")

    # Meta
    data_sources_used: List[str] = Field(default_factory=list, description="List of documents analyzed")


# =============================================================================
# AGENT STATE SCHEMAS (for LangGraph orchestration)
# =============================================================================

class AnalystReport(BaseModel):
    """Output from a specialist analyst agent."""
    analyst_type: Literal["team", "market", "product", "gtm", "traction", "competition", "moat", "risk"]
    findings: dict
    key_insights: List[str]
    concerns: List[str]
    confidence: float = Field(ge=0, le=1)
    citations: List[Citation] = Field(default_factory=list)


class DiligenceState(BaseModel):
    """State object for the multi-agent diligence workflow."""
    company_name: str
    data_room_path: str
    documents: List[DocumentChunk] = Field(default_factory=list)
    analyst_reports: List[AnalystReport] = Field(default_factory=list)
    draft_memo: Optional[InvestmentMemo] = None
    critique_history: List[str] = Field(default_factory=list)
    revision_count: int = 0
    status: Literal["ingesting", "analyzing", "synthesizing", "reviewing", "complete", "failed"] = "ingesting"
    llm_calls: List[dict] = Field(default_factory=list)
    total_cost: float = 0.0


# =============================================================================
# EXAMPLE USAGE
# =============================================================================

if __name__ == "__main__":
    # Validate schemas work
    print("Validating schemas...")

    # Test citation
    citation = Citation(
        source_file="pitch_deck.pdf",
        page_or_slide=3,
        quote="$50B TAM growing 25% annually"
    )
    print(f"Citation: {citation.quote}")

    # Test risk
    risk = Risk(
        category=RiskCategory.TECHNICAL,
        description="Scale-up from lab to manufacturing unproven",
        mitigation="Partner with contract manufacturer"
    )
    print(f"Risk: {risk.description}")

    print("\nAll schemas validated successfully!")
    print(f"\nMemo sections: Executive Summary, Management Team, Market Opportunity,")
    print(f"Business Model, Product & Technology, GTM Strategy, Traction & Momentum,")
    print(f"Competitive Landscape, Moat & Defensibility, Risks & Open Questions, Investment Fit")
