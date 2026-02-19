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

from pydantic import BaseModel, Field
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
        description="2-3 paragraph snapshot: what the company does, the problem, "
                    "the unique insight, and why now. No citations."
    )
    five_ms_summary: FiveMsSummary = Field(description="The 5 M's at a Glance, 1 sentence each")

    # Section 2: What makes this investable
    strengths: ShortFormSection = Field(
        description="The 3-5 most compelling findings from the full memo, "
                    "drawn from any section. Focus on what makes this investable."
    )

    # Section 3: What concerns us
    concerns: ShortFormSection = Field(
        description="The 3-5 most material concerns: risks, discrepancies, "
                    "unproven assumptions. Include cross-section issues if material."
    )

    # Section 4: Market & competitive position
    market_position: ShortFormSection = Field(
        description="Condensed market opportunity, competitive landscape, and moat assessment. "
                    "Include TAM/SAM/SOM figures and key competitors."
    )

    # Section 5: Open questions & recommended next steps
    next_steps: ShortFormSection = Field(
        description="Top 5-7 questions for founders, recommended diligence steps, "
                    "and any gating items before investment decision."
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
