"""
Pydantic models for enrichment data.

These are the data contracts between enrichment providers and the synthesis agent.
Every enriched data point carries source attribution, timestamps, and confidence scores.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Literal
from datetime import datetime
from enum import Enum


class EnrichmentSource(str, Enum):
    """Which provider produced this data."""
    GEMINI_SEARCH = "gemini_search"
    LINKEDIN = "linkedin"
    USPTO_PATENTSVIEW = "uspto_patentsview"
    SEC_EDGAR = "sec_edgar"


class ConfidenceLevel(str, Enum):
    HIGH = "high"       # Direct match from authoritative source (e.g., USPTO, SEC)
    MEDIUM = "medium"   # Partial match or inferred (e.g., Gemini search)
    LOW = "low"         # Weak signal, unverified


# =============================================================================
# BASE DATA POINT
# =============================================================================

class EnrichedDataPoint(BaseModel):
    """Base class for all enriched data points."""
    source: EnrichmentSource
    fetched_at: datetime = Field(default_factory=datetime.utcnow)
    confidence: ConfidenceLevel = ConfidenceLevel.MEDIUM
    raw_source_url: Optional[str] = Field(
        default=None,
        description="URL of the original source — powers the (Source) hyperlinks in output"
    )
    notes: Optional[str] = None


# =============================================================================
# FOUNDER VERIFICATION
# =============================================================================

class FounderVerification(EnrichedDataPoint):
    """Verification of a founder's background via web search."""
    founder_name: str
    linkedin_url: Optional[str] = None
    current_title: Optional[str] = None
    current_company: Optional[str] = None
    education: List[str] = Field(default_factory=list)
    prior_companies: List[str] = Field(default_factory=list)
    notable_achievements: List[str] = Field(default_factory=list)
    discrepancies_with_memo: List[str] = Field(
        default_factory=list,
        description="Differences between what the memo says and what web search found"
    )
    verification_summary: Optional[str] = None


# =============================================================================
# LINKEDIN PROFILE DATA
# =============================================================================

class LinkedInExperience(BaseModel):
    """A single work experience entry from LinkedIn."""
    title: str
    company: str
    date_range: Optional[str] = None
    duration: Optional[str] = None
    description: Optional[str] = None
    is_current: bool = False

class LinkedInEducation(BaseModel):
    """A single education entry from LinkedIn."""
    school: str
    degree: Optional[str] = None
    field_of_study: Optional[str] = None
    date_range: Optional[str] = None

class LinkedInPost(BaseModel):
    """A single LinkedIn post from a founder."""
    text: str
    posted_date: Optional[str] = None
    num_likes: int = 0
    num_comments: int = 0
    num_reposts: int = 0

class LinkedInCompanyPost(BaseModel):
    """A single LinkedIn post from the company page."""
    text: str
    posted_date: Optional[str] = None
    num_likes: int = 0
    num_comments: int = 0
    num_reposts: int = 0
    post_url: Optional[str] = None

class LinkedInCompanyActivity(EnrichedDataPoint):
    """Company LinkedIn page activity."""
    company_name: str
    company_linkedin_url: str
    recent_posts: List[LinkedInCompanyPost] = Field(default_factory=list)


class LinkedInProfile(EnrichedDataPoint):
    """Full LinkedIn profile data for a founder."""
    founder_name: str
    linkedin_url: str
    headline: Optional[str] = None
    about: Optional[str] = None
    location: Optional[str] = None
    follower_count: Optional[int] = None
    connection_count: Optional[int] = None
    current_company: Optional[str] = None
    current_title: Optional[str] = None
    experiences: List[LinkedInExperience] = Field(default_factory=list)
    educations: List[LinkedInEducation] = Field(default_factory=list)
    skills: List[str] = Field(default_factory=list)
    recent_posts: List[LinkedInPost] = Field(default_factory=list)


# =============================================================================
# COMPETITOR FUNDING
# =============================================================================

class CompetitorFunding(EnrichedDataPoint):
    """Funding data for a competitor found via web search."""
    competitor_name: str
    total_funding: Optional[str] = None
    last_round_type: Optional[str] = None
    last_round_amount: Optional[str] = None
    last_round_date: Optional[str] = None
    key_investors: List[str] = Field(default_factory=list)
    valuation: Optional[str] = None
    employee_count: Optional[str] = None
    headquarters: Optional[str] = None


# =============================================================================
# COMPANY NEWS
# =============================================================================

class CompanyNewsItem(EnrichedDataPoint):
    """A recent news item about the target company or its market."""
    headline: str
    summary: str
    date: Optional[str] = None
    url: Optional[str] = None
    relevance: Optional[str] = Field(
        default=None,
        description="Why this news item matters for the investment thesis"
    )


# =============================================================================
# PATENT DATA
# =============================================================================

class PatentRecord(BaseModel):
    """A single patent record from USPTO PatentsView."""
    patent_number: Optional[str] = None
    title: str
    abstract: Optional[str] = None
    filing_date: Optional[str] = None
    grant_date: Optional[str] = None
    status: Literal["granted", "pending", "expired", "unknown"] = "unknown"
    assignee: Optional[str] = None
    inventors: List[str] = Field(default_factory=list)
    claims_count: Optional[int] = None
    cpc_codes: List[str] = Field(default_factory=list)
    source_url: Optional[str] = None


class PatentLandscape(EnrichedDataPoint):
    """Summary of patent landscape for a technology area."""
    search_query: str
    company_patents: List[PatentRecord] = Field(default_factory=list)
    competitor_patents: List[PatentRecord] = Field(default_factory=list)
    total_patents_found: int = 0
    landscape_summary: Optional[str] = None


# =============================================================================
# SEC FILING DATA
# =============================================================================

class SECFiling(EnrichedDataPoint):
    """Data from an SEC EDGAR filing."""
    company_name: str
    cik: Optional[str] = None
    ticker: Optional[str] = None
    filing_type: Optional[str] = None  # 10-K, 10-Q, 8-K
    filing_date: Optional[str] = None
    revenue: Optional[str] = None
    net_income: Optional[str] = None
    total_assets: Optional[str] = None
    industry: Optional[str] = None


# =============================================================================
# MARKET VALIDATION
# =============================================================================

class MarketValidation(EnrichedDataPoint):
    """Market data found via web search to validate or challenge memo claims."""
    topic: str
    finding: str
    supports_memo: Optional[bool] = Field(
        default=None,
        description="True if finding supports memo claims, False if contradicts, None if neutral"
    )
    memo_claim: Optional[str] = Field(
        default=None,
        description="The specific memo claim this data point addresses"
    )


# =============================================================================
# ENRICHMENT TARGETS & AGGREGATE RESULTS
# =============================================================================

class EnrichmentTargets(BaseModel):
    """Extracted targets from the Phase 1 memo for enrichment lookups."""
    company_name: str
    founder_names: List[str] = Field(default_factory=list)
    founder_linkedin_urls: dict = Field(
        default_factory=dict,
        description="Map of founder name -> LinkedIn URL, populated by Gemini provider or user input"
    )
    company_linkedin_url: Optional[str] = Field(
        default=None,
        description="Company LinkedIn page URL, provided by user for company posts enrichment"
    )
    competitor_names: List[str] = Field(default_factory=list)
    patent_keywords: List[str] = Field(default_factory=list)
    customer_names: List[str] = Field(
        default_factory=list,
        description="Named B2B customers/partners to verify via SEC filings"
    )
    market_claims: List[str] = Field(
        default_factory=list,
        description="Specific market size or growth claims to verify"
    )
    technology_keywords: List[str] = Field(
        default_factory=list,
        description="Key technology terms for patent and news search"
    )


class EnrichmentResults(BaseModel):
    """Complete output from all enrichment providers."""
    targets: EnrichmentTargets
    founder_verifications: List[FounderVerification] = Field(default_factory=list)
    linkedin_profiles: List[LinkedInProfile] = Field(default_factory=list)
    company_activity: Optional[LinkedInCompanyActivity] = None
    competitor_funding: List[CompetitorFunding] = Field(default_factory=list)
    company_news: List[CompanyNewsItem] = Field(default_factory=list)
    patent_landscape: Optional[PatentLandscape] = None
    sec_filings: List[SECFiling] = Field(default_factory=list)
    market_validations: List[MarketValidation] = Field(default_factory=list)

    # Metadata
    providers_used: List[str] = Field(default_factory=list)
    providers_failed: List[str] = Field(default_factory=list)
    total_api_calls: int = 0
    total_enrichment_time_seconds: float = 0.0

    def to_synthesis_context(self) -> str:
        """Format enrichment results as a structured text block for the synthesis agent prompt."""
        sections = []

        # Founder verifications
        if self.founder_verifications:
            lines = ["## Founder Verifications"]
            for fv in self.founder_verifications:
                parts = [f"- {fv.founder_name}:"]
                if fv.current_title and fv.current_company:
                    parts.append(f"currently {fv.current_title} at {fv.current_company}.")
                if fv.education:
                    parts.append(f"Education: {', '.join(fv.education)}.")
                if fv.prior_companies:
                    parts.append(f"Prior companies: {', '.join(fv.prior_companies)}.")
                if fv.notable_achievements:
                    parts.append(f"Notable: {', '.join(fv.notable_achievements)}.")
                if fv.discrepancies_with_memo:
                    parts.append(f"DISCREPANCIES: {'; '.join(fv.discrepancies_with_memo)}.")
                if fv.verification_summary:
                    parts.append(fv.verification_summary)
                url_tag = f" (Source: {fv.raw_source_url})" if fv.raw_source_url else ""
                parts.append(f"Confidence: {fv.confidence.value}{url_tag}")
                lines.append(" ".join(parts))
            sections.append("\n".join(lines))

        # LinkedIn profiles
        if self.linkedin_profiles:
            lines = ["## LinkedIn Profiles"]
            for lp in self.linkedin_profiles:
                parts = [f"- {lp.founder_name}:"]
                if lp.headline:
                    parts.append(f'"{lp.headline}".')
                if lp.current_title and lp.current_company:
                    parts.append(f"Currently {lp.current_title} at {lp.current_company}.")
                if lp.educations:
                    edu_strs = [f"{e.school} ({e.degree})" if e.degree else e.school for e in lp.educations[:3]]
                    parts.append(f"Education: {', '.join(edu_strs)}.")
                if lp.experiences:
                    prior = [f"{e.title} at {e.company}" for e in lp.experiences if not e.is_current][:3]
                    if prior:
                        parts.append(f"Prior roles: {', '.join(prior)}.")
                if lp.follower_count:
                    parts.append(f"{lp.follower_count:,} LinkedIn followers.")
                if lp.recent_posts:
                    parts.append(f"{len(lp.recent_posts)} recent posts.")
                    top_post = max(lp.recent_posts, key=lambda p: p.num_likes)
                    if top_post.text:
                        parts.append(f'Top post ({top_post.num_likes} likes): "{top_post.text[:150]}..."')
                parts.append(f"Source: {lp.linkedin_url}")
                lines.append(" ".join(parts))
            sections.append("\n".join(lines))

        # Company LinkedIn activity
        if self.company_activity and self.company_activity.recent_posts:
            ca = self.company_activity
            lines = [f"## Company LinkedIn Activity ({ca.company_name})"]
            lines.append(f"Source: {ca.company_linkedin_url}")
            if ca.notes:
                lines.append(f"Assessment: {ca.notes}")
            lines.append(f"{len(ca.recent_posts)} recent posts (top by engagement):")
            sorted_posts = sorted(ca.recent_posts, key=lambda p: p.num_likes, reverse=True)
            for post in sorted_posts[:8]:
                date_str = f" ({post.posted_date})" if post.posted_date else ""
                engagement = f"{post.num_likes} likes, {post.num_comments} comments"
                lines.append(f'- "{post.text[:200]}..."{date_str} — {engagement}')
            sections.append("\n".join(lines))

        # Competitor funding
        if self.competitor_funding:
            lines = ["## Competitor Funding"]
            for cf in self.competitor_funding:
                parts = [f"- {cf.competitor_name}:"]
                if cf.total_funding:
                    parts.append(f"Total raised: {cf.total_funding}.")
                if cf.last_round_type and cf.last_round_amount:
                    parts.append(f"Last round: {cf.last_round_type} ({cf.last_round_amount}")
                    if cf.last_round_date:
                        parts[-1] += f", {cf.last_round_date}"
                    parts[-1] += ")."
                if cf.key_investors:
                    parts.append(f"Investors: {', '.join(cf.key_investors)}.")
                if cf.valuation:
                    parts.append(f"Valuation: {cf.valuation}.")
                if cf.employee_count:
                    parts.append(f"~{cf.employee_count} employees.")
                url_tag = f" (Source: {cf.raw_source_url})" if cf.raw_source_url else ""
                parts.append(f"Confidence: {cf.confidence.value}{url_tag}")
                lines.append(" ".join(parts))
            sections.append("\n".join(lines))

        # Company news
        if self.company_news:
            lines = ["## Recent Company News"]
            for ni in self.company_news:
                date_str = f" ({ni.date})" if ni.date else ""
                url_str = f" (Source: {ni.url})" if ni.url else ""
                lines.append(f"- {ni.headline}{date_str}: {ni.summary}{url_str}")
                if ni.relevance:
                    lines.append(f"  Relevance: {ni.relevance}")
            sections.append("\n".join(lines))

        # Patent landscape
        if self.patent_landscape:
            pl = self.patent_landscape
            lines = ["## Patent Landscape"]
            lines.append(f"Search: {pl.search_query}")
            lines.append(f"Total patents found: {pl.total_patents_found}")
            if pl.company_patents:
                lines.append(f"\nCompany patents ({len(pl.company_patents)}):")
                for p in pl.company_patents[:10]:
                    status_str = f" [{p.status}]" if p.status != "unknown" else ""
                    date_str = f" (filed {p.filing_date})" if p.filing_date else ""
                    lines.append(f"  - {p.patent_number or 'N/A'}: {p.title}{status_str}{date_str}")
            if pl.competitor_patents:
                lines.append(f"\nCompetitor patents ({len(pl.competitor_patents)}):")
                for p in pl.competitor_patents[:10]:
                    assignee_str = f" [{p.assignee}]" if p.assignee else ""
                    lines.append(f"  - {p.patent_number or 'N/A'}: {p.title}{assignee_str}")
            lines.append(f"Confidence: {pl.confidence.value}")
            sections.append("\n".join(lines))

        # SEC filings
        if self.sec_filings:
            lines = ["## SEC Filings (B2B Customer Validation)"]
            for sf in self.sec_filings:
                parts = [f"- {sf.company_name}"]
                if sf.cik:
                    parts.append(f"(CIK: {sf.cik})")
                if sf.ticker:
                    parts.append(f"[{sf.ticker}]")
                if sf.filing_type and sf.filing_date:
                    parts.append(f"— {sf.filing_type} filed {sf.filing_date}")
                if sf.industry:
                    parts.append(f"— Industry: {sf.industry}")
                url_str = f" (Source: {sf.raw_source_url})" if sf.raw_source_url else ""
                parts.append(url_str)
                lines.append(" ".join(parts))
            sections.append("\n".join(lines))

        # Market validations
        if self.market_validations:
            lines = ["## Market Validations"]
            for mv in self.market_validations:
                verdict = ""
                if mv.supports_memo is True:
                    verdict = "SUPPORTS"
                elif mv.supports_memo is False:
                    verdict = "CONTRADICTS"
                else:
                    verdict = "NEUTRAL"
                claim_str = f' (memo claim: "{mv.memo_claim}")' if mv.memo_claim else ""
                url_str = f" (Source: {mv.raw_source_url})" if mv.raw_source_url else ""
                lines.append(f"- [{verdict}] {mv.topic}{claim_str}: {mv.finding}{url_str}")
            sections.append("\n".join(lines))

        if not sections:
            return "(No enrichment data available)"

        # Metadata
        meta = f"\nProviders used: {', '.join(self.providers_used)}"
        if self.providers_failed:
            meta += f"\nProviders failed: {', '.join(self.providers_failed)}"
        meta += f"\nTotal API calls: {self.total_api_calls}"
        meta += f"\nEnrichment time: {self.total_enrichment_time_seconds:.1f}s"

        return "\n\n".join(sections) + "\n" + meta
