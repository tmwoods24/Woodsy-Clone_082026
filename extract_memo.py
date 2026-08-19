"""
Full Memo Extraction for VC Diligence Agent

Extracts a complete investment memo from ingested documents,
respecting the ground truth hierarchy (diligence research > company materials).
"""

import os
import sys
import json
import re
import time
import traceback
from enum import Enum
from pathlib import Path
from typing import List, Optional, Dict, Union, get_origin, get_args
from datetime import date
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

from dotenv import load_dotenv
load_dotenv()

from openai import OpenAI
from pydantic import BaseModel

from ingest import ingest_dataroom, IngestionResult
from schemas import (
    DocumentChunk, SourceCategory, SOURCE_PRIORITY,
    InvestmentMemo, ExecutiveSummary, FiveMsSummary,
    ManagementTeam, Founder, MarketOpportunity, MarketSizing,
    BusinessModel, RevenueModel, ProductTechnology, GTMStrategy,
    TractionMomentum, CompetitiveLandscape, MoatDefensibility,
    RisksOpenQuestions, Risk, RiskCategory, InvestmentFit,
    Citation, SynthesisOutput, CrossSectionIssue,
    ShortFormMemo, ShortFormSection
)
from rag_setup import initialize_rag, RAGManager
from specialist_prompts import SPECIALIST_PROMPTS, BASE_RULES, build_ic_base_rules, IC_RISK_ANALYST_PROMPT
from enrichment.manager import EnrichmentManager
from enrichment.config import EnrichmentConfig, DEFAULT_ENRICHMENT_CONFIG
from enrichment.schemas import EnrichmentResults


# =============================================================================
# TOKEN USAGE TRACKING
# =============================================================================

class TokenUsage:
    """Thread-safe accumulator for LLM input/output token counts."""

    def __init__(self):
        self.input_tokens = 0
        self.output_tokens = 0
        self._lock = threading.Lock()

    def add(self, input_tokens: int, output_tokens: int):
        with self._lock:
            self.input_tokens += input_tokens
            self.output_tokens += output_tokens

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens

    def summary(self) -> str:
        return (
            f"Tokens — input: {self.input_tokens:,} | "
            f"output: {self.output_tokens:,} | "
            f"total: {self.total_tokens:,}"
        )

    def __repr__(self) -> str:
        return f"TokenUsage(input={self.input_tokens}, output={self.output_tokens})"


# =============================================================================
# SECTION QUERIES FOR SEMANTIC RETRIEVAL
# =============================================================================

# Single query per section (for backward compatibility)
SECTION_QUERIES = {
    "Executive Summary": """
        What is the company's mission, problem being solved, and unique insight?
        What traction and momentum has the company achieved?
        What are the key highlights across team, market, business model, and competitive moat?
    """,
    "Management Team": """
        Who are the founders and key team members?
        What is their domain expertise, startup experience, and technical background?
        What gaps exist in the team? What is their commitment level and coachability?
    """,
    "Market Opportunity": """
        What customer pain is being addressed? Who is the ideal customer?
        What is the TAM, SAM, and SOM? How was market sizing calculated?
        What is the wedge market? What are the macro tailwinds and adoption barriers?
    """,
    "Business Model": """
        How does the company make money? Who pays and what is the pricing model?
        What is the revenue model (SaaS, hardware, consumables, licensing)?
        What are the gross margins, unit economics, and capital intensity?
    """,
    "Product & Technology": """
        What is the product and technical breakthrough?
        What is the technology readiness level (TRL) and proof that it works?
        What are the technical risks, scale-up challenges, and manufacturability concerns?
    """,
    "Go-To-Market Strategy": """
        Who is the first buyer and how will the company reach them?
        What is the channel strategy, sales cycle, and go-to-market plan?
        What regulatory hurdles or partnerships are needed?
    """,
    "Traction & Momentum": """
        What accomplishments, customers, pilots, or revenue has the company achieved?
        What third-party validation, awards, or grants have they received?
        What is the fundraising history and technical/commercial milestones?
    """,
    "Competitive Landscape": """
        How do customers solve this problem today? Who are the competitors?
        Why is this solution meaningfully better? What is the differentiation?
        What competitive advantages exist and how durable are they?
    """,
    "Moat & Defensibility": """
        What prevents competitors from copying this solution?
        What intellectual property, regulatory barriers, or network effects exist?
        What are the switching costs and how does the moat strengthen over time?
    """,
    "Risks & Open Questions": """
        What could kill this company? What are the biggest risks?
        What assumptions are unproven? What execution bottlenecks exist?
        What questions should we ask the founders? What external dependencies exist?
    """,
}


# =============================================================================
# QUERY EXPANSION FOR IMPROVED RETRIEVAL
# =============================================================================

# Multiple queries per section for better coverage
SECTION_QUERY_EXPANSIONS = {
    "Executive Summary": [
        "What is the company's mission, problem being solved, and unique value proposition?",
        "What traction, revenue, customers, and key milestones has the company achieved?",
        "What makes this company's approach unique? What is the key insight or breakthrough?",
        "Summarize the team background, market size, and business model briefly.",
    ],
    "Management Team": [
        "Who are the founders and what are their backgrounds, education, and prior experience?",
        "What domain expertise do the founders have in this industry or technology?",
        "What startup or entrepreneurial experience does the team have?",
        "What are the team's gaps in skills, experience, or functional areas?",
        "Is the team full-time committed? How coachable are they?",
    ],
    "Market Opportunity": [
        "What is the TAM (Total Addressable Market)? How was it calculated?",
        "What is the SAM (Serviceable Addressable Market) and SOM (Serviceable Obtainable Market)?",
        "What customer pain or problem is being addressed? How urgent is it?",
        "Who is the ideal customer profile (ICP)? What is the wedge market or initial target segment?",
        "What macro trends or tailwinds support this market? What are the adoption barriers?",
    ],
    "Business Model": [
        "How does the company make money? What is the revenue model?",
        "Who pays for the product? What is the pricing strategy or pricing model?",
        "What are the gross margins, unit economics, and contribution margins?",
        "Is the revenue recurring (SaaS, subscription) or one-time (hardware, services)?",
        "What is the capital intensity? Working capital requirements?",
    ],
    "Product & Technology": [
        "What is the product? What does it do and how does it work?",
        "What is the technical breakthrough or innovation? What makes it novel?",
        "What is the Technology Readiness Level (TRL)? Has it been proven to work?",
        "What proof exists that the technology works? Performance data, test results, prototypes?",
        "What are the technical risks? Scale-up challenges? Manufacturability concerns?",
    ],
    "Go-To-Market Strategy": [
        "Who is the first buyer or initial customer? How will the company reach them?",
        "What is the channel strategy? Direct sales, partners, OEMs, online?",
        "What is the sales cycle length? How long to close a deal?",
        "What proof points or validation do customers need before buying?",
        "What regulatory approvals or partnerships are required to go to market?",
    ],
    "Traction & Momentum": [
        "What revenue, customers, or pilots has the company achieved?",
        "What are the key accomplishments and milestones to date?",
        "What third-party validation, awards, grants, or recognition has the company received?",
        "What is the fundraising history? Previous rounds, investors, amounts raised?",
        "What are the upcoming technical and commercial milestones?",
    ],
    "Competitive Landscape": [
        "Who are the main competitors? What are their products and market positions?",
        "How do customers solve this problem today? What are the alternatives?",
        "Why is this solution meaningfully better than existing alternatives?",
        "What is the key differentiation? Cost, performance, features, or other factors?",
        "How durable is the competitive advantage? Can competitors easily replicate it?",
    ],
    "Moat & Defensibility": [
        "What prevents competitors from copying this solution?",
        "What intellectual property (patents, trade secrets, know-how) does the company have?",
        "What regulatory barriers, certifications, or approvals create defensibility?",
        "Are there network effects, data advantages, or workflow lock-in?",
        "What switching costs exist? How does the moat strengthen over time?",
    ],
    "Risks & Open Questions": [
        "What could kill this company? What are the biggest existential risks?",
        "What key assumptions are unproven? What needs to be validated?",
        "What execution risks or bottlenecks could delay or derail the company?",
        "What market, technology, or regulatory risks exist?",
        "What external dependencies (partners, suppliers, approvals) create risk?",
    ],
}


# =============================================================================
# PROMPT TEMPLATES
# =============================================================================

SYSTEM_PROMPT = """You are an expert VC analyst preparing an investment memo.

CRITICAL RULES:
1. GROUND TRUTH HIERARCHY: When facts conflict between sources, ALWAYS use the higher priority source:
   - Priority 1 (HIGHEST): diligence_research - Your team's verified findings
   - Priority 2: third_party - External analyst reports
   - Priority 3: customer_reference - Customer interviews
   - Priority 4: company_provided - Pitch deck, company docs
   - Priority 5 (LOWEST): web_research - General web info

2. When company-provided figures conflict with diligence research, USE the diligence research figure and note the discrepancy in the discrepancies field. NEVER invent, hallucinate, or assume numbers that are not explicitly stated in the source documents.

3. INLINE CITATIONS: Embed citations directly in your text, NOT in a separate citations array.
   Format: (category, Document Name, pg. X)
   - Use human-readable category names WITHOUT underscores: "diligence research", "third party", "customer reference", "company provided", "web research"
   - Example: "$9B TAM (third party, Rhoic_Market analysis.docx, pg. 1)"
   - If no page number is available, omit the pg. part: "(company provided, Rhoic.pdf)"
   - Place citations immediately after the claim they support, within the same sentence or at the end of it.
   - Leave the "citations" array EMPTY (citations: []) in your JSON output — all citations go inline in the text.
   - EXCEPTION: Do NOT include inline citations in the Executive Summary or the five_ms fields. Those sections should read cleanly without citation markers.

4. Be intellectually honest - flag gaps, unverified claims, and risks.

5. Use the exact field names and structure provided in the schema.

6. EXTRACT AGGRESSIVELY: Do NOT leave fields null when the documents contain relevant data.
   Analytical estimates, ranges, scenario calculations, and contextual figures all count as valid data.
   A field should only be null if the documents genuinely say nothing about it.

7. Use neutral, factual language. Avoid subjective adjectives like 'compelling', 'promising',
   'significant', 'strong', 'impressive'. State facts plainly and let readers draw their own conclusions.

8. DISCREPANCY TRACKING: For each section, actively look for contradictions between company materials
   (priority 4) and diligence research (priority 1) or third-party reports (priority 2).
   List these in the 'discrepancies' field with both claims and their sources."""


def nodes_to_chunks(nodes) -> List[DocumentChunk]:
    """Convert LlamaIndex NodeWithScore objects back to DocumentChunk objects."""
    from schemas import DocumentType

    chunks = []
    for node_with_score in nodes:
        node = node_with_score.node
        metadata = node.metadata

        # Reconstruct DocumentChunk from node metadata
        # Note: source_type is DocumentType enum, source_category is SourceCategory enum
        source_type_str = metadata.get("source_type", "PDF")
        source_category_str = metadata.get("source_category", "COMPANY_PROVIDED")

        # Convert string to enum (handle both uppercase enum names and enum values)
        try:
            # Try as enum member name first (e.g., "PDF")
            source_type = DocumentType[source_type_str.upper()]
        except (KeyError, AttributeError):
            try:
                # Try as enum value (e.g., "pdf")
                source_type = DocumentType(source_type_str)
            except (ValueError, AttributeError):
                # Fallback to PDF
                source_type = DocumentType.PDF

        try:
            source_category = SourceCategory[source_category_str.upper()]
        except (KeyError, AttributeError):
            try:
                source_category = SourceCategory(source_category_str)
            except (ValueError, AttributeError):
                source_category = SourceCategory.COMPANY_PROVIDED

        chunk = DocumentChunk(
            source_file=metadata.get("source_file", "Unknown"),
            source_type=source_type,
            source_category=source_category,
            page_or_slide=metadata.get("page_or_slide"),
            section_title=metadata.get("section_title"),
            content=node.text,
            metadata={k: v for k, v in metadata.items() if k not in ["source_file", "source_type", "source_category"]},
            chunk_id=metadata.get("chunk_id")
        )
        chunks.append(chunk)

    return chunks


def retrieve_with_query_expansion(
    rag_manager,
    section_name: str,
    top_k_per_query: int = 10,
    use_expansion: bool = True,
    filters: Optional[Dict] = None,
    verbose: bool = False
) -> List[DocumentChunk]:
    """
    Retrieve chunks using query expansion for better coverage

    Args:
        rag_manager: RAG manager instance
        section_name: Name of the memo section
        top_k_per_query: Number of chunks to retrieve per query
        use_expansion: Use multiple queries (True) or single query (False)
        filters: Metadata filters (e.g., {"source_category": "DILIGENCE_RESEARCH"})
        verbose: Print retrieval details

    Returns:
        Deduplicated list of relevant chunks
    """
    if use_expansion and section_name in SECTION_QUERY_EXPANSIONS:
        # Use multiple queries
        queries = SECTION_QUERY_EXPANSIONS[section_name]

        if verbose:
            print(f"  [EXPAND] Using {len(queries)} queries for better coverage")
            if filters:
                print(f"  [FILTER] Applying filters: {filters}")

        all_chunks = []
        seen_chunk_ids = set()

        for i, query in enumerate(queries, 1):
            if verbose:
                print(f"    Query {i}/{len(queries)}: {query[:80]}...")

            # Retrieve chunks for this query
            results = rag_manager.retrieve(query.strip(), top_k=top_k_per_query, filters=filters)
            query_chunks = nodes_to_chunks(results)

            # Deduplicate by chunk_id
            for chunk in query_chunks:
                chunk_id = chunk.chunk_id or f"{chunk.source_file}_{chunk.page_or_slide}_{hash(chunk.content[:100])}"
                if chunk_id not in seen_chunk_ids:
                    seen_chunk_ids.add(chunk_id)
                    all_chunks.append(chunk)

        if verbose:
            print(f"  [OK] Retrieved {len(all_chunks)} unique chunks from {len(queries)} queries")

        # Sort by priority (diligence research first)
        all_chunks.sort(key=lambda c: c.priority)

        return all_chunks

    else:
        # Fallback to single query
        query = SECTION_QUERIES.get(section_name, "").strip()

        if verbose:
            print(f"  [SEARCH] Single query: {query[:100]}...")
            if filters:
                print(f"  [FILTER] Applying filters: {filters}")

        results = rag_manager.retrieve(query, top_k=top_k_per_query, filters=filters)
        return nodes_to_chunks(results)


DEFAULT_CATEGORY_ALLOCATION: Dict[SourceCategory, Optional[int]] = {
    SourceCategory.DILIGENCE_RESEARCH: None,   # All — highest priority, small corpus
    SourceCategory.THIRD_PARTY: 10,
    SourceCategory.CUSTOMER_REFERENCE: 8,
    SourceCategory.COMPANY_PROVIDED: 12,       # Data room docs get their own pool
    SourceCategory.WEB_RESEARCH: 5,
}


def retrieve_with_category_diversity(
    rag_manager,
    all_chunks: List[DocumentChunk],
    section_name: str,
    category_allocation: Optional[Dict[SourceCategory, Optional[int]]] = None,
    use_expansion: bool = True,
    verbose: bool = False,
) -> List[DocumentChunk]:
    """
    Retrieve chunks with per-category semantic search to prevent diligence docs
    from dominating all retrieval slots.

    Each source category gets its own retrieval pool so company_provided docs
    (term sheets, financials) compete only against other company_provided docs,
    not against comprehensive diligence summaries.

    Args:
        rag_manager: RAG manager instance
        all_chunks: All ingested chunks for this company
        section_name: Name of the memo section
        category_allocation: Per-category chunk caps (None = include all)
        use_expansion: Use multiple queries per category
        verbose: Print retrieval details

    Returns:
        Merged, deduplicated chunks sorted by source priority
    """
    if category_allocation is None:
        category_allocation = DEFAULT_CATEGORY_ALLOCATION

    # Detect which categories are actually present
    present_categories = {chunk.source_category for chunk in all_chunks}

    merged: List[DocumentChunk] = []
    seen_ids: set = set()

    def _add_chunk(chunk: DocumentChunk):
        chunk_id = chunk.chunk_id or f"{chunk.source_file}_{chunk.page_or_slide}_{hash(chunk.content[:100])}"
        if chunk_id not in seen_ids:
            seen_ids.add(chunk_id)
            merged.append(chunk)

    for category, alloc in category_allocation.items():
        if category not in present_categories:
            continue

        if alloc is None:
            # Include all chunks from this category directly (no semantic filtering)
            if verbose:
                cat_chunks = [c for c in all_chunks if c.source_category == category]
                print(f"  [CAT] {category.value}: including all {len(cat_chunks)} chunks directly")
            for chunk in all_chunks:
                if chunk.source_category == category:
                    _add_chunk(chunk)
        else:
            # Semantic retrieval filtered to this category
            num_queries = len(SECTION_QUERY_EXPANSIONS.get(section_name, [SECTION_QUERIES.get(section_name, "")]))
            top_k_per_query = max(alloc // max(num_queries, 1), 3)

            if verbose:
                print(f"  [CAT] {category.value}: semantic retrieval (alloc={alloc}, top_k_per_query={top_k_per_query})")

            category_chunks = retrieve_with_query_expansion(
                rag_manager=rag_manager,
                section_name=section_name,
                top_k_per_query=top_k_per_query,
                use_expansion=use_expansion,
                filters={"source_category": category.value},
                verbose=False,
            )

            # Enforce per-category cap after deduplication
            added = 0
            for chunk in category_chunks:
                if added >= alloc:
                    break
                _add_chunk(chunk)
                added += 1

            if verbose:
                print(f"  [CAT] {category.value}: added {added} chunks")

    # Return sorted by source priority (highest trust first)
    merged.sort(key=lambda c: c.priority)
    return merged


def build_extraction_prompt(
    section_name: str,
    schema_description: str,
    chunks: List[DocumentChunk],
    company_name: str
) -> str:
    """Build extraction prompt with prioritized chunks."""

    # Sort chunks by priority (lower number = higher priority)
    sorted_chunks = sorted(chunks, key=lambda c: c.priority)

    # Format chunks with priority labels
    formatted_chunks = []
    for chunk in sorted_chunks:
        priority_label = f"[PRIORITY {chunk.priority}] [{chunk.source_category.value}]"
        source_info = f"{chunk.source_file}"
        if chunk.page_or_slide:
            source_info += f" (page/slide {chunk.page_or_slide})"

        formatted_chunks.append(
            f"{priority_label} {source_info}\n{chunk.content[:3000]}"
        )

    chunks_text = "\n\n---\n\n".join(formatted_chunks[:50])  # Limit to 50 most relevant

    return f"""Extract the {section_name} section for {company_name}.

CRITICAL INSTRUCTIONS:
1. Priority 1 sources (diligence_research) override Priority 4 sources (company_provided) when facts conflict.
2. ONLY use numbers and facts that are EXPLICITLY stated in the documents below. NEVER invent, assume, or hallucinate figures. If a number does not appear in the documents, do not include it.
3. Extract data even when it is NOT explicitly labeled with a term like "SAM" or "SOM":
   - A diligence paragraph estimating "the realistic serviceable market is $500M-$1.5B" IS the SAM.
   - A bottoms-up calculation like "2 OEMs x 750 sites x 20% conversion x $25k = $3.75M/year" IS the SOM.
   - But a sub-market segment size (like "depth filters are $2.3B-$5.0B") is NOT the SAM unless the source explicitly says it represents the company's serviceable market.
4. When a source provides a range, include the full range as the field value.
5. When diligence research provides a different figure than the company's own claims, prefer the diligence figure and note the discrepancy.
6. Fill every field you can. Only use null when the documents genuinely contain NO relevant information for that field.
7. Populate the 'discrepancies' field with any conflicts between sources. Format each as:
   "[Claim from Source A] vs [Claim from Source B]" with file names.

DOCUMENTS (sorted by priority - use higher priority sources when conflicts exist):

{chunks_text}

---

OUTPUT SCHEMA:
{schema_description}

CITATION REQUIREMENTS:
- Every factual claim, number, or substantive statement MUST have an inline citation embedded directly in the text.
- Format: (category, Document Name, pg. X)
  - Use human-readable category names WITHOUT underscores: "diligence research", "third party", "customer reference", "company provided", "web research"
  - Example: "The TAM is estimated at $9B (third party, Rhoic_Market analysis.docx, pg. 1)"
  - If no page number: "(company provided, Rhoic.pdf)"
- Place citations right after the claim they support.
- Do NOT populate the "citations" array in JSON. Set it to an empty list: "citations": []
- Aim for at least 3-5 inline citations per section. More is better.

Return ONLY valid JSON matching the schema."""


# =============================================================================
# SECTION EXTRACTORS
# =============================================================================

_LONE_SURROGATE_RE = re.compile(r"[\ud800-\udfff]")

# Models with adaptive thinking on by default (effort="high"), where thinking
# tokens share the same max_tokens budget as the visible response. Section
# extraction is grounded, schema-bound work — not the deep reasoning "high"
# effort is meant for — so these get stepped down to "medium" to keep that
# budget for actual output. Models not in this set (e.g. Haiku 4.5) don't
# support the effort parameter at all and are left untouched.
_EFFORT_CAPABLE_MODELS = {"claude-sonnet-5", "claude-opus-5"}


def _strip_lone_surrogates(text: str) -> str:
    """
    Remove unpaired UTF-16 surrogate codepoints. These show up when a model's
    response is cut off mid-character (e.g. a stylized Unicode bold/italic
    character split across the max_tokens boundary) and otherwise crash any
    later utf-8 encode (e.g. writing the memo JSON to disk).
    """
    return _LONE_SURROGATE_RE.sub("", text)


def _check_truncated(is_anthropic: bool, response) -> None:
    """Raise if the response was cut off at the token limit instead of finishing naturally."""
    if is_anthropic:
        if response.stop_reason == "max_tokens":
            raise RuntimeError("LLM response truncated (stop_reason=max_tokens)")
    else:
        if response.choices[0].finish_reason == "length":
            raise RuntimeError("LLM response truncated (finish_reason=length)")


def _get_anthropic_text(response) -> str:
    """
    Return the first text block's content from an Anthropic response.

    When adaptive thinking fires (Sonnet 5 / Opus 5 at effort levels above
    "low"), response.content is prefixed with a ThinkingBlock before the
    actual TextBlock answer — content[0] is only reliably text when thinking
    didn't trigger for that particular call, which varies request to request.
    """
    for block in response.content:
        if block.type == "text":
            return block.text
    raise ValueError("No text block found in Anthropic response")


def _derive_sector_stage_from_template(template_config) -> tuple[Optional[str], Optional[str]]:
    """
    Compose (sector, stage) from a template's Guided Setup selections.

    Returns None for either piece that wasn't actually set, rather than a
    composed string with a dangling separator -- callers fall back (e.g. to
    inference) for whatever comes back None.
    """
    if template_config is None or template_config.guided_route_tags is None:
        return None, None
    tags = template_config.guided_route_tags
    stage = tags.stage[0] if tags.stage else None

    sector_parts = []
    if tags.focus_category:
        from web.diligence_lens_catalog import DILIGENCE_LENS_CATALOG
        focus_entry = DILIGENCE_LENS_CATALOG.get(tags.focus_category)
        sector_parts.append(focus_entry["focus_label"] if focus_entry else tags.focus_category)

    if tags.sub_vertical:
        sub_vertical_label = tags.sub_vertical
        if tags.focus_category:
            from web.diligence_lens_defaults import get_subverticals
            for v in get_subverticals(tags.focus_category):
                if v["vertical_id"] == tags.sub_vertical:
                    sub_vertical_label = v["vertical_label"]
                    break
        sector_parts.append(sub_vertical_label)

    sector = " / ".join(sector_parts) if sector_parts else None
    return sector, stage


def _infer_sector_stage(chunks: List["DocumentChunk"], company_name: str) -> dict:
    """
    Cheap Haiku fallback to infer sector/stage from the dataroom when Guided
    Setup didn't supply them (no template, or template fields left blank).
    Best-effort only -- returns {} on any failure rather than blocking the memo.
    """
    try:
        import anthropic
        sample = "\n\n".join(c.content[:1000] for c in chunks[:8])
        response = anthropic.Anthropic().messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=200,
            temperature=0.1,
            messages=[{
                "role": "user",
                "content": (
                    f"Based on this excerpt from {company_name}'s data room, infer:\n"
                    '- "sector": a short industry/sector label (e.g. "Fintech", '
                    '"Climate & Energy / Water Technology")\n'
                    '- "stage": the funding stage (e.g. "Pre-Seed", "Seed", "Series A")\n\n'
                    "Return ONLY a JSON object with these two keys, using null for either "
                    f"one that truly can't be inferred.\n\nEXCERPT:\n{sample}"
                ),
            }],
        )
        return _extract_json_from_text(_get_anthropic_text(response))
    except Exception as e:
        print(f"  [WARN] Sector/stage inference failed: {e}")
        return {}


def _infer_thesis_theme(chunks: List["DocumentChunk"], company_name: str, deal_context: Optional[str]) -> Optional[str]:
    """
    Cheap Haiku fallback (IC memo only) to infer a short freeform label for this
    specific deal's investment thesis rationale -- NOT matched against any fixed
    taxonomy (none exists in this app). Weights deal_context when present, since
    the fund's own stated rationale is the most authoritative signal available.
    Best-effort only -- returns None on any failure.
    """
    try:
        import anthropic
        sample = "\n\n".join(c.content[:1000] for c in chunks[:8])
        context_line = f'\n\nThe fund has stated this rationale for the deal: "{deal_context}"' if deal_context else ""
        response = anthropic.Anthropic().messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=100,
            temperature=0.1,
            messages=[{
                "role": "user",
                "content": (
                    f"Based on this excerpt from {company_name}'s data room, write a short "
                    '(3-6 word) freeform label describing THIS SPECIFIC deal\'s investment '
                    'thesis -- e.g. "AI-native vertical SaaS" or "Water Infrastructure / '
                    'Climate Adaptation". Do not match against any predefined category list; '
                    f"invent a label specific to this deal.{context_line}\n\n"
                    'Return ONLY a JSON object: {"thesis_theme": "..."} — use null if it '
                    f"truly can't be inferred.\n\nEXCERPT:\n{sample}"
                ),
            }],
        )
        result = _extract_json_from_text(_get_anthropic_text(response))
        return result.get("thesis_theme") or None
    except Exception as e:
        print(f"  [WARN] Thesis theme inference failed: {e}")
        return None


def _infer_amount_raising(chunks: List["DocumentChunk"], company_name: str, sections: dict) -> Optional[str]:
    """
    Determine the company's total round size (IC memo only) — distinct from the
    fund's own check size. Priority: reuse InvestmentFit.raise_amount if a
    template already extracted that optional section (avoids a redundant call,
    reuses an already-vetted extractor for this exact figure — checked against
    the raw `sections` dict since InvestmentMemo isn't constructed yet at this
    point in the pipeline); else a cheap Haiku fallback identical in shape to
    _infer_sector_stage; else None.
    """
    investment_fit = sections.get("investment_fit") or {}
    if isinstance(investment_fit, dict) and investment_fit.get("raise_amount"):
        return investment_fit["raise_amount"]

    try:
        import anthropic
        sample = "\n\n".join(c.content[:1000] for c in chunks[:8])
        response = anthropic.Anthropic().messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=100,
            temperature=0.1,
            messages=[{
                "role": "user",
                "content": (
                    f"Based on this excerpt from {company_name}'s data room, infer the "
                    "TOTAL round size the company is raising in this financing (not any "
                    'single investor\'s check size). Return ONLY a JSON object: '
                    '{"amount_raising": "..."} (e.g. "$3M Seed round") — use null if it '
                    f"truly can't be inferred.\n\nEXCERPT:\n{sample}"
                ),
            }],
        )
        result = _extract_json_from_text(_get_anthropic_text(response))
        return result.get("amount_raising") or None
    except Exception as e:
        print(f"  [WARN] Amount raising inference failed: {e}")
        return None


def _extract_json_from_text(text: str) -> dict:
    """Extract JSON from LLM response, handling markdown code fences."""
    text = _strip_lone_surrogates(text)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    match = re.search(r"```(?:json)?\s*\n?(.*?)\n?```", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass

    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1:
        try:
            return json.loads(text[start : end + 1])
        except json.JSONDecodeError:
            pass

    raise ValueError(f"Could not extract JSON from response:\n{text[:500]}...")


def extract_section(
    client,
    section_name: str,
    schema_class: type[BaseModel],
    chunks: List[DocumentChunk],
    company_name: str,
    model: str = "gpt-5.6-sol",
    system_prompt: str = None,
    max_retries: int = 3,
    token_counter: Optional["TokenUsage"] = None,
) -> dict:
    """Extract a single section using the LLM with retry logic for rate limits.

    Supports both OpenAI and Anthropic clients. The client type is auto-detected.
    Uses specialist system prompt if provided, otherwise falls back to generic.
    """
    if system_prompt is None:
        system_prompt = SYSTEM_PROMPT

    is_anthropic = hasattr(client, "messages") and not hasattr(client, "chat")

    # Get schema description from Pydantic model
    schema_json = json.dumps(schema_class.model_json_schema(), indent=2)

    prompt = build_extraction_prompt(
        section_name=section_name,
        schema_description=schema_json,
        chunks=chunks,
        company_name=company_name
    )

    for attempt in range(max_retries):
        try:
            if is_anthropic:
                extra_kwargs = {}
                if model in _EFFORT_CAPABLE_MODELS:
                    extra_kwargs["output_config"] = {"effort": "medium"}
                else:
                    extra_kwargs["temperature"] = 0.1  # deprecated/rejected on adaptive-thinking models
                response = client.messages.create(
                    model=model,
                    max_tokens=16000,
                    system=system_prompt,
                    messages=[{"role": "user", "content": prompt}],
                    **extra_kwargs,
                )
                _check_truncated(is_anthropic, response)
                if token_counter:
                    token_counter.add(response.usage.input_tokens, response.usage.output_tokens)
                return _extract_json_from_text(_get_anthropic_text(response))
            else:
                response = client.chat.completions.create(
                    model=model,
                    max_tokens=16000,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": prompt}
                    ],
                    response_format={"type": "json_object"},
                    temperature=0.1
                )
                _check_truncated(is_anthropic, response)
                if token_counter:
                    token_counter.add(response.usage.prompt_tokens, response.usage.completion_tokens)
                return _extract_json_from_text(response.choices[0].message.content)
        except Exception as e:
            if "rate_limit" in str(e).lower() or "429" in str(e) or "overloaded" in str(e).lower() or "truncated" in str(e).lower():
                wait_time = 15 * (attempt + 1)  # 15s, 30s, 45s
                print(f"    Retrying after error: {e} (waiting {wait_time}s)")
                time.sleep(wait_time)
            else:
                raise e

    raise Exception(f"Failed after {max_retries} retries")


# =============================================================================
# PHASE 2: SYNTHESIS LAYER
# =============================================================================

def synthesize_memo(
    client,
    memo: InvestmentMemo,
    model: str = "gpt-5.6-sol",
    verbose: bool = True,
    max_retries: int = 3,
    enrichment_results: Optional[EnrichmentResults] = None,
    token_counter: Optional[TokenUsage] = None,
    memo_mode: str = "diligence",
    deal_context: Optional[str] = None,
) -> SynthesisOutput:
    """
    Phase 2 synthesis: cross-reference all 10 specialist sections and produce
    a revised Executive Summary, cross-section issues, and coherence notes.

    Args:
        client: OpenAI or Anthropic client
        memo: The assembled InvestmentMemo from Phase 1
        model: Model to use for synthesis
        verbose: Print progress
        max_retries: Retry count for rate limits
        memo_mode: "diligence" or "ic_decision" — selects the synthesis prompt
        deal_context: Free-text deal rationale (ic_decision mode only), used to
            calibrate the rewritten Executive Summary's tone

    Returns:
        SynthesisOutput with revised exec summary and cross-section analysis
    """
    if memo_mode == "ic_decision":
        from specialist_prompts import IC_SYNTHESIS_AGENT_PROMPT
        synthesis_prompt = IC_SYNTHESIS_AGENT_PROMPT.replace(
            BASE_RULES, build_ic_base_rules(deal_context)
        )
    else:
        from specialist_prompts import SYNTHESIS_AGENT_PROMPT
        synthesis_prompt = SYNTHESIS_AGENT_PROMPT

    is_anthropic = hasattr(client, "messages") and not hasattr(client, "chat")

    # Serialize all 10 sections to JSON for the synthesis agent
    section_data = {
        "executive_summary": memo.executive_summary.model_dump(mode="json"),
        "management_team": memo.management_team.model_dump(mode="json"),
        "market_opportunity": memo.market_opportunity.model_dump(mode="json"),
        "business_model": memo.business_model.model_dump(mode="json"),
        "product_technology": memo.product_technology.model_dump(mode="json"),
        "gtm_strategy": memo.gtm_strategy.model_dump(mode="json"),
        "traction_momentum": memo.traction_momentum.model_dump(mode="json"),
        "competitive_landscape": memo.competitive_landscape.model_dump(mode="json"),
        "moat_defensibility": memo.moat_defensibility.model_dump(mode="json"),
        "risks_open_questions": memo.risks_open_questions.model_dump(mode="json"),
    }

    # Get the output schema
    schema_json = json.dumps(SynthesisOutput.model_json_schema(), indent=2)

    prompt = f"""You are reviewing a complete investment memo for {memo.company_name}.

Below are the outputs from 10 specialist analysts who each extracted their section independently.
They did NOT see each other's work. Your job is to synthesize them into a coherent whole.

COMPANY: {memo.company_name}
SECTOR: {memo.sector}
STAGE: {memo.stage}

=== ALL 10 SPECIALIST SECTION OUTPUTS ===

{json.dumps(section_data, indent=2, default=str)}

=== END OF SECTION OUTPUTS ===

OUTPUT SCHEMA:
{schema_json}

INSTRUCTIONS:
1. Rewrite the Executive Summary using insights from ALL 9 other sections. The Five M's must directly
   reflect the specialist findings, not just RAG-retrieved chunks. Do NOT include inline citations
   in the Executive Summary — it should read clean.
2. Identify cross-section contradictions, gaps, and tensions.
3. Note any null fields in one section where another section contains relevant data.
4. Generate additional questions for founders based on cross-section analysis.
5. Provide a brief coherence assessment.
6. If REAL-TIME ENRICHMENT DATA is provided below, embed relevant findings into the appropriate
   section text fields as EXTERNAL: prefixed lines. See system prompt for formatting rules.

Return ONLY valid JSON matching the SynthesisOutput schema."""

    # Append enrichment context if available
    if enrichment_results:
        enrichment_context = enrichment_results.to_synthesis_context()
        if enrichment_context:
            prompt += f"\n\n{enrichment_context}"

    for attempt in range(max_retries):
        try:
            if is_anthropic:
                # Kept at default (high) effort deliberately — synthesis does real
                # cross-section judgment (reconciling conflicting source claims,
                # forming the investment signal), unlike the grounded, schema-bound
                # section extractions above. Give it a larger budget instead of
                # capping its reasoning.
                extra_kwargs = {}
                if model not in _EFFORT_CAPABLE_MODELS:
                    extra_kwargs["temperature"] = 0.1  # deprecated/rejected on adaptive-thinking models
                # Anthropic requires streaming (not a blocking call) once a request
                # could plausibly run past 10 minutes, which this max_tokens risks.
                full_text = ""
                with client.messages.stream(
                    model=model,
                    max_tokens=32000,
                    system=synthesis_prompt,
                    messages=[{"role": "user", "content": prompt}],
                    **extra_kwargs,
                ) as stream:
                    for chunk in stream.text_stream:
                        full_text += chunk
                    response = stream.get_final_message()
                _check_truncated(is_anthropic, response)
                if token_counter:
                    token_counter.add(response.usage.input_tokens, response.usage.output_tokens)
                raw = _extract_json_from_text(full_text)
            else:
                response = client.chat.completions.create(
                    model=model,
                    max_tokens=32000,
                    messages=[
                        {"role": "system", "content": synthesis_prompt},
                        {"role": "user", "content": prompt}
                    ],
                    response_format={"type": "json_object"},
                    temperature=0.1
                )
                _check_truncated(is_anthropic, response)
                if token_counter:
                    token_counter.add(response.usage.prompt_tokens, response.usage.completion_tokens)
                raw = _extract_json_from_text(response.choices[0].message.content)

            return SynthesisOutput(**raw)

        except Exception as e:
            if "rate_limit" in str(e).lower() or "429" in str(e) or "overloaded" in str(e).lower() or "truncated" in str(e).lower():
                wait_time = 15 * (attempt + 1)
                if verbose:
                    print(f"    Synthesis retryable error: {e} (waiting {wait_time}s)")
                time.sleep(wait_time)
            else:
                raise e

    raise Exception(f"Synthesis failed after {max_retries} retries")


def apply_synthesis(memo: InvestmentMemo, synthesis: SynthesisOutput, verbose: bool = True) -> InvestmentMemo:
    """
    Apply synthesis results back onto the memo.

    Patches the Executive Summary, adds cross-section issues,
    and appends additional founder questions.
    """
    # Replace Executive Summary with the synthesized version
    memo.executive_summary = synthesis.revised_executive_summary

    # Add cross-section issues
    memo.cross_section_issues = synthesis.cross_section_issues

    # Add coherence notes
    memo.synthesis_notes = synthesis.coherence_notes

    # Append additional founder questions to the Risks section
    if synthesis.additional_questions_for_founders:
        if memo.risks_open_questions.questions_for_founders is None:
            memo.risks_open_questions.questions_for_founders = []
        existing = set(memo.risks_open_questions.questions_for_founders)
        for q in synthesis.additional_questions_for_founders:
            if q not in existing:
                memo.risks_open_questions.questions_for_founders.append(q)

    # Hard cap: max 15 actual questions (topic headers don't count toward cap)
    MAX_FOUNDER_QUESTIONS = 15
    if memo.risks_open_questions.questions_for_founders:
        capped = []
        q_count = 0
        for item in memo.risks_open_questions.questions_for_founders:
            is_header = not str(item).strip().endswith('?') and len(str(item)) < 60
            if is_header:
                capped.append(item)
            elif q_count < MAX_FOUNDER_QUESTIONS:
                capped.append(item)
                q_count += 1
            # else: skip — over the cap
        memo.risks_open_questions.questions_for_founders = capped

    if verbose:
        print(f"  [SYNTHESIS] Executive Summary rewritten with full context")
        print(f"  [SYNTHESIS] {len(synthesis.cross_section_issues)} cross-section issues identified")
        if synthesis.recovered_fields:
            print(f"  [SYNTHESIS] {len(synthesis.recovered_fields)} field recoveries noted")
        q_total = len([q for q in (memo.risks_open_questions.questions_for_founders or []) if str(q).strip().endswith('?')])
        print(f"  [SYNTHESIS] {q_total} founder questions (capped at {MAX_FOUNDER_QUESTIONS})")

    return memo


def _normalize_for_dedup(text: str) -> set:
    """Extract key numbers and lowercased words for fuzzy dedup comparison."""
    import re
    # Extract all numbers (including decimals and percentages)
    numbers = set(re.findall(r'[\d]+(?:\.[\d]+)?%?', text.lower()))
    # Extract meaningful words (4+ chars, skip common words)
    skip = {'with', 'that', 'this', 'from', 'their', 'have', 'been', 'were', 'will',
            'than', 'more', 'also', 'which', 'about', 'into', 'other', 'some'}
    words = set(w for w in re.findall(r'[a-z]{4,}', text.lower()) if w not in skip)
    return numbers | words


def deduplicate_discrepancies(memo, verbose: bool = True):
    """Remove duplicate discrepancies across memo sections.

    Keeps each discrepancy only in the first section where it appears.
    Uses fuzzy matching: if two discrepancies share >60% of their key
    words/numbers, they're considered duplicates.
    """
    section_attrs = [
        'management_team', 'market_opportunity', 'business_model',
        'product_technology', 'gtm_strategy', 'traction_momentum',
        'competitive_landscape', 'moat_defensibility',
    ]

    seen_signatures = []  # list of (normalized_set, section_attr, index)
    removals = []  # (section_attr, index) pairs to remove

    for attr in section_attrs:
        section = getattr(memo, attr, None)
        if not section:
            continue
        discrepancies = getattr(section, 'discrepancies', None) or []
        for i, d in enumerate(discrepancies):
            d_norm = _normalize_for_dedup(str(d))
            if not d_norm:
                continue
            # Check against all previously seen discrepancies
            is_dup = False
            for seen_norm, seen_attr, seen_idx in seen_signatures:
                overlap = d_norm & seen_norm
                union = d_norm | seen_norm
                if union and len(overlap) / len(union) > 0.5:
                    is_dup = True
                    break
            if is_dup:
                removals.append((attr, i))
            else:
                seen_signatures.append((d_norm, attr, i))

    # Remove duplicates (iterate in reverse to preserve indices)
    removed_count = 0
    for attr, idx in sorted(removals, key=lambda x: x[1], reverse=True):
        section = getattr(memo, attr)
        section.discrepancies.pop(idx)
        removed_count += 1

    if verbose and removed_count:
        print(f"  [DEDUP] Removed {removed_count} duplicate discrepancies across sections")

    return memo


def generate_short_form_memo(
    client,
    memo: InvestmentMemo,
    model: str = "gpt-5.6-sol",
    verbose: bool = True,
    max_retries: int = 3,
    token_counter: Optional[TokenUsage] = None,
    memo_mode: str = "diligence",
    deal_context: Optional[str] = None,
    target_pages: int = 5,
) -> ShortFormMemo:
    """
    Generate a condensed short form memo from the full investment memo.

    Runs AFTER synthesis so it has access to the complete, cross-referenced
    memo including enrichment data and cross-section issues.

    Args:
        client: OpenAI or Anthropic client
        memo: The fully synthesized InvestmentMemo
        model: Model to use
        verbose: Print progress
        max_retries: Retry count for rate limits
        memo_mode: "diligence" or "ic_decision" — selects the short-form prompt
        deal_context: Free-text deal rationale (ic_decision mode only), used to
            calibrate the investment_signal sentence's tone
        target_pages: Approximate target length, 5-10 printed pages (default 5)

    Returns:
        ShortFormMemo with condensed, decision-oriented content
    """
    target_pages = max(5, min(10, target_pages))

    if memo_mode == "ic_decision":
        from specialist_prompts import IC_SHORT_FORM_PROMPT
        short_form_prompt = IC_SHORT_FORM_PROMPT.replace(
            BASE_RULES, build_ic_base_rules(deal_context)
        )
        snapshot_instruction = "1. Write the company_snapshot as ~100 words describing the business only — no citations."
        strengths_instruction = (
            '3. For strengths: pick the 3-5 most investable findings from ANY section. Write as '
            'bullets ("- ") each led by a bolded 2-4 word tag, one specific sentence each — '
            'e.g. "- **Founder-market fit:** CEO has 12 years at Dow Chemical with 3 prior exits."'
        )
        concerns_instruction = (
            "4. Leave concerns unset (null) — diligence is closed, and accepted risks belong in "
            "Key Risks & Mitigants (item 6) instead of a separate concerns list."
        )
        market_instruction = (
            "5. For market_position: same tagged-bullet format as strengths above — bolded "
            "2-4 word tag per bullet, one sentence each. Not a narrative paragraph."
        )
        next_steps_instruction = (
            '6. For next_steps: set heading to "Key Risks & Mitigants" and condense the 3-5 '
            "most material risks with their mitigations (or an explicit statement that a risk "
            "was accepted unmitigated), written as tagged bullets same style as strengths. "
            "Do NOT include founder questions or diligence next steps — diligence is closed "
            "for this memo type."
        )
    else:
        from specialist_prompts import SHORT_FORM_PROMPT
        short_form_prompt = SHORT_FORM_PROMPT
        snapshot_instruction = "1. Write the company_snapshot as a clean 2-3 paragraph overview — no citations."
        strengths_instruction = "3. For strengths: pick the 3-5 most investable findings from ANY section. Be specific."
        concerns_instruction = "4. For concerns: pick the 3-5 most material risks. Prioritize discrepancies and contradictions."
        market_instruction = "5. For market_position: condense market, competitive, and moat into one cohesive narrative."
        next_steps_instruction = "6. For next_steps: list the top 5-7 questions and recommended diligence steps."

    short_form_prompt = short_form_prompt.replace(
        "Total content should fit in approximately 5 printed pages (11pt font, 1-inch margins)",
        f"Total content should fit in approximately {target_pages} printed pages (11pt font, 1-inch margins)",
    )

    is_anthropic = hasattr(client, "messages") and not hasattr(client, "chat")

    # Serialize the full memo for the LLM
    memo_json = memo.model_dump_json(indent=2)
    schema_json = json.dumps(ShortFormMemo.model_json_schema(), indent=2)

    prompt = f"""You are condensing a complete investment memo for {memo.company_name}.

Below is the full investment memo with all 10 specialist sections, synthesis results,
and any enrichment data. Your job is to extract the most decision-relevant findings
into a concise 5-page brief.

COMPANY: {memo.company_name}
SECTOR: {memo.sector}
STAGE: {memo.stage}

=== FULL INVESTMENT MEMO ===

{memo_json}

=== END OF MEMO ===

OUTPUT SCHEMA:
{schema_json}

INSTRUCTIONS:
{snapshot_instruction}
2. Condense each of the 5 M's to exactly one sentence with specific data.
{strengths_instruction}
{concerns_instruction}
{market_instruction}
{next_steps_instruction}
7. The investment_signal should be one honest sentence.

Return ONLY valid JSON matching the ShortFormMemo schema."""

    if verbose:
        print(f"  [SHORT FORM] Generating condensed 5-page brief...")

    for attempt in range(max_retries):
        try:
            if is_anthropic:
                extra_kwargs = {}
                if model not in _EFFORT_CAPABLE_MODELS:
                    extra_kwargs["temperature"] = 0.1  # deprecated/rejected on adaptive-thinking models
                response = client.messages.create(
                    model=model,
                    max_tokens=16000,
                    system=short_form_prompt,
                    messages=[{"role": "user", "content": prompt}],
                    **extra_kwargs,
                )
                _check_truncated(is_anthropic, response)
                if token_counter:
                    token_counter.add(response.usage.input_tokens, response.usage.output_tokens)
                raw = _extract_json_from_text(_get_anthropic_text(response))
            else:
                response = client.chat.completions.create(
                    model=model,
                    max_tokens=16000,
                    messages=[
                        {"role": "system", "content": short_form_prompt},
                        {"role": "user", "content": prompt}
                    ],
                    response_format={"type": "json_object"},
                    temperature=0.1
                )
                _check_truncated(is_anthropic, response)
                if token_counter:
                    token_counter.add(response.usage.prompt_tokens, response.usage.completion_tokens)
                raw = _extract_json_from_text(response.choices[0].message.content)

            result = ShortFormMemo(**raw)
            if verbose:
                print(f"  [SHORT FORM] Brief generated successfully")
            return result

        except Exception as e:
            if "rate_limit" in str(e).lower() or "429" in str(e) or "overloaded" in str(e).lower() or "truncated" in str(e).lower():
                wait_time = 15 * (attempt + 1)
                if verbose:
                    print(f"    Short form rate limit hit, waiting {wait_time}s...")
                time.sleep(wait_time)
            else:
                raise e

    raise Exception(f"Short form generation failed after {max_retries} retries")


def extract_full_memo(
    dataroom_path: str,
    company_name: str,
    model: str = "gpt-5.6-sol",
    verbose: bool = True,
    use_rag: bool = True,
    top_k: int = 20,
    use_query_expansion: bool = True,
    use_synthesis: bool = True,
    use_enrichment: bool = True,
    enrichment_config: Optional[EnrichmentConfig] = None,
    founder_linkedin_urls: Optional[dict] = None,
    company_linkedin_url: Optional[str] = None,
    job_id: Optional[str] = None,
    template_config: Optional["TemplateConfig"] = None,
    memo_mode: str = "diligence",
    deal_context: Optional[str] = None,
    recommendation_check_size: Optional[str] = None,
    memo_writer: Optional[str] = None,
) -> InvestmentMemo:
    """
    Extract a complete investment memo from a data room.

    Args:
        dataroom_path: Path to the company's data room folder
        company_name: Name of the company
        model: OpenAI model to use
        verbose: Print progress
        use_rag: Use semantic retrieval (True) or pass all chunks (False)
        top_k: Number of chunks to retrieve per section (if use_rag=True)
        use_query_expansion: Use multiple queries per section for better coverage
        use_synthesis: Run Phase 2 synthesis to cross-reference sections and rewrite exec summary
        memo_mode: "diligence" (default, pre-investment) or "ic_decision" (post-investment
            IC presentation memo) — swaps prompt tone/risk-section framing, see specialist_prompts.py
        deal_context: Free-text description of the fund's actual conviction/rationale for this
            deal (ic_decision mode only) — calibrates tone, see build_ic_base_rules()
        recommendation_check_size: e.g. "$50,000 follow-on" (ic_decision mode only)
        memo_writer: Name of the person generating the memo (ic_decision mode only)

    Returns:
        Complete InvestmentMemo object
    """

    # Initialize LLM client based on model name
    if model.startswith("claude-"):
        import anthropic
        client = anthropic.Anthropic()
    else:
        client = OpenAI()

    token_counter = TokenUsage()

    # Ingest documents
    if verbose:
        print(f"\n{'='*60}")
        print(f"Extracting Investment Memo for: {company_name}")
        print(f"{'='*60}\n")
        print("Step 1: Ingesting documents...")

    result = ingest_dataroom(dataroom_path, verbose=False)
    chunks = result.chunks

    if verbose:
        by_cat = result.by_category()
        print(f"  Total chunks: {len(chunks)}")
        for cat in sorted(by_cat.keys(), key=lambda c: SOURCE_PRIORITY.get(c, 99)):
            print(f"    [{SOURCE_PRIORITY.get(cat)}] {cat.value}: {len(by_cat[cat])} chunks")

    # Initialize RAG if enabled
    rag_manager = None
    if use_rag:
        if verbose:
            print(f"\nStep 1.5: Indexing documents for semantic retrieval...")

        # Use job-specific collection so vectors persist for chat queries
        rag_config = None
        if job_id:
            from rag_config import RAGConfig
            try:
                from web.config import CHROMA_DB_DIR
                chroma_dir = CHROMA_DB_DIR
            except ImportError:
                chroma_dir = "./chroma_db"
            rag_config = RAGConfig(
                collection_name=f"job_{job_id}",
                chroma_db_dir=chroma_dir,
            )

        rag_manager = initialize_rag(config=rag_config, load_existing=False)

        # Use intelligent caching (checks if reindexing is needed)
        rag_manager.index_with_cache(chunks, show_progress=False)

        if verbose:
            stats = rag_manager.get_stats()
            print(f"  [OK] Indexed {stats['num_vectors']} vectors")
            print(f"  [OK] Will retrieve top-{top_k} relevant chunks per section")

    # Compile template overrides (Phase 1.4 — no-op when template_config is None)
    compiled = None
    if template_config is not None:
        import asyncio
        from web.template_compiler import compile_template_for_generation
        compiled = asyncio.run(
            compile_template_for_generation(
                template_config,
                base_specialist_prompts=SPECIALIST_PROMPTS,
                base_section_queries={
                    s.section_id: SECTION_QUERY_EXPANSIONS.get(
                        s.specialist_prompt_key,
                        [SECTION_QUERIES.get(s.specialist_prompt_key, "")],
                    )
                    for s in template_config.sections
                },
            )
        )

    # Extract each section
    sections = {}
    all_retrieved_sources = []  # Track every source file actually retrieved across sections

    section_configs = [
        ("Executive Summary", ExecutiveSummary, "executive_summary"),
        ("Management Team", ManagementTeam, "management_team"),
        ("Market Opportunity", MarketOpportunity, "market_opportunity"),
        ("Business Model", BusinessModel, "business_model"),
        ("Product & Technology", ProductTechnology, "product_technology"),
        ("Go-To-Market Strategy", GTMStrategy, "gtm_strategy"),
        ("Traction & Momentum", TractionMomentum, "traction_momentum"),
        ("Competitive Landscape", CompetitiveLandscape, "competitive_landscape"),
        ("Moat & Defensibility", MoatDefensibility, "moat_defensibility"),
        ("Risks & Open Questions", RisksOpenQuestions, "risks_open_questions"),
    ]

    # IC mode: same 10 analytical frameworks, tone/risk-framing swapped for a
    # post-investment memo. See specialist_prompts.py build_ic_base_rules().
    if memo_mode == "ic_decision":
        ic_base_rules = build_ic_base_rules(deal_context)
        active_specialist_prompts = {
            name: prompt.replace(BASE_RULES, ic_base_rules)
            for name, prompt in SPECIALIST_PROMPTS.items()
        }
        active_specialist_prompts["Risks & Open Questions"] = IC_RISK_ANALYST_PROMPT.replace(
            BASE_RULES, ic_base_rules
        )
    else:
        active_specialist_prompts = SPECIALIST_PROMPTS

    def _process_section(section_name, schema_class, field_name, section_index):
        """Process a single section: retrieve chunks + extract via LLM.

        Returns (field_name, section_data, retrieved_sources) or raises on failure.
        """
        if verbose:
            print(f"\n  [{section_index+1}/10] Extracting {section_name}...")

        # Template compiler overrides (Phase 1.4 — active only when compiled is not None)
        section_id = field_name
        if compiled is not None:
            specialist_prompt = compiled["compiled_prompts"].get(
                section_id, active_specialist_prompts.get(section_name)
            )
            if use_rag and rag_manager:
                params = compiled["retrieval_params"].get(section_id, {})
                tpq = params.get("top_k_per_query", top_k)
                override_queries = compiled["compiled_queries"].get(section_id, [])
                seen_ids: set = set()
                relevant_chunks = []
                for q in override_queries:
                    results = rag_manager.retrieve(q.strip(), top_k=tpq)
                    for chunk in nodes_to_chunks(results):
                        cid = (
                            chunk.chunk_id
                            or f"{chunk.source_file}_{hash(chunk.content[:100])}"
                        )
                        if cid not in seen_ids:
                            seen_ids.add(cid)
                            relevant_chunks.append(chunk)
                relevant_chunks.sort(key=lambda c: c.priority)
            else:
                relevant_chunks = chunks
            retrieved_sources = [c.source_file for c in relevant_chunks]
            section_data = extract_section(
                client=client,
                section_name=section_name,
                schema_class=schema_class,
                chunks=relevant_chunks,
                company_name=company_name,
                model=model,
                system_prompt=specialist_prompt,
                token_counter=token_counter,
            )
            if verbose:
                print(f"  [{section_index+1}/10] {section_name} DONE")
            return field_name, section_data, retrieved_sources

        # Get relevant chunks using per-category semantic retrieval or all chunks
        if use_rag and rag_manager:
            relevant_chunks = retrieve_with_category_diversity(
                rag_manager=rag_manager,
                all_chunks=chunks,
                section_name=section_name,
                use_expansion=use_query_expansion,
                verbose=verbose,
            )

            if verbose:
                by_cat = {}
                for chunk in relevant_chunks:
                    cat = chunk.source_category
                    by_cat[cat] = by_cat.get(cat, 0) + 1
                cat_summary = ", ".join([f"{cat.value}: {count}" for cat, count in sorted(by_cat.items(), key=lambda x: SOURCE_PRIORITY.get(x[0], 99))])
                print(f"  [{section_index+1}/10] {section_name}: {len(relevant_chunks)} chunks ({cat_summary})")
        else:
            relevant_chunks = chunks

        # Track retrieved sources
        retrieved_sources = [chunk.source_file for chunk in relevant_chunks]

        # Use specialist prompt if available
        specialist_prompt = active_specialist_prompts.get(section_name)
        if verbose and specialist_prompt:
            analyst_line = specialist_prompt.split('\n')[0]
            print(f"  [{section_index+1}/10] {section_name} specialist: {analyst_line[:60]}...")

        section_data = extract_section(
            client=client,
            section_name=section_name,
            schema_class=schema_class,
            chunks=relevant_chunks,
            company_name=company_name,
            model=model,
            system_prompt=specialist_prompt,
            token_counter=token_counter,
        )

        if verbose:
            print(f"  [{section_index+1}/10] {section_name} DONE")

        return field_name, section_data, retrieved_sources

    # Run all sections in parallel (I/O-bound LLM calls benefit from concurrency)
    max_workers = min(10, len(section_configs))  # One thread per section
    if verbose:
        print(f"\nStep 2: Extracting {len(section_configs)} sections in parallel (max_workers={max_workers})...")

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_section = {
            executor.submit(_process_section, name, schema, field, idx): (name, field)
            for idx, (name, schema, field) in enumerate(section_configs)
        }

        for future in as_completed(future_to_section):
            section_name, field_name = future_to_section[future]
            try:
                field_name, section_data, retrieved_sources = future.result()
                sections[field_name] = section_data
                all_retrieved_sources.extend(retrieved_sources)
            except Exception as e:
                if verbose:
                    print(f"  [ERR] Error extracting {section_name}: {e}")
                sections[field_name] = None

    if verbose:
        completed = sum(1 for v in sections.values() if v is not None)
        print(f"\n  [OK] Parallel extraction complete: {completed}/{len(section_configs)} sections succeeded")

    # Helper to build placeholder defaults for a Pydantic model, handling nested models
    def _build_defaults(model_class):
        """Recursively build placeholder values for all fields of a Pydantic model."""
        data = {}
        for field_name, field_info in model_class.model_fields.items():
            annotation = field_info.annotation
            # Handle Optional[X] (Union[X, None])
            origin = get_origin(annotation)
            if origin is Union:
                args = get_args(annotation)
                if type(None) in args:
                    data[field_name] = None
                    continue
                annotation = args[0]
                origin = get_origin(annotation)

            if annotation is str:
                data[field_name] = "[Data unavailable]"
            elif annotation is int or annotation is float:
                data[field_name] = 0
            elif annotation is bool:
                data[field_name] = False
            elif origin is list or annotation is list:
                data[field_name] = []
            elif isinstance(annotation, type) and issubclass(annotation, BaseModel):
                data[field_name] = _build_defaults(annotation)
            elif isinstance(annotation, type) and issubclass(annotation, Enum):
                # Use the first enum member as a placeholder
                members = list(annotation)
                data[field_name] = members[0].value if members else None
            else:
                data[field_name] = None
        return data

    # Helper to safely build section (handle None from failed extractions)
    def safe_section(schema_class, data):
        # Always start with valid defaults, then overlay actual data on top.
        # This ensures missing/invalid fields in partial LLM responses get filled in.
        defaults = _build_defaults(schema_class)
        if data and isinstance(data, dict):
            defaults.update(data)
        try:
            return schema_class(**defaults)
        except Exception as e:
            print(f"    Warning: Could not create {schema_class.__name__} with validation: {e}")
            # Try again with just the defaults (LLM data may have bad values)
            try:
                return schema_class(**_build_defaults(schema_class))
            except Exception:
                return schema_class.model_construct(**_build_defaults(schema_class))

    # Resolve sector/stage: Guided Setup selections first, then a cheap
    # Haiku inference over the dataroom for whatever's still missing.
    sector, stage = _derive_sector_stage_from_template(template_config)
    if sector is None or stage is None:
        inferred = _infer_sector_stage(chunks, company_name)
        sector = sector or inferred.get("sector") or "Not specified"
        stage = stage or inferred.get("stage") or "Not specified"

    # IC mode only: infer the header-table fields that have no other source.
    thesis_theme = None
    amount_raising = None
    if memo_mode == "ic_decision":
        thesis_theme = _infer_thesis_theme(chunks, company_name, deal_context) or "Not specified"
        amount_raising = _infer_amount_raising(chunks, company_name, sections) or "Not specified"

    # Build the full memo
    memo = InvestmentMemo(
        company_name=company_name,
        sector=sector,
        stage=stage,
        date_prepared=date.today(),
        prepared_by="AI Diligence Agent",
        memo_type=memo_mode,
        memo_writer=memo_writer,
        thesis_theme=thesis_theme,
        amount_raising=amount_raising,
        recommendation_check_size=recommendation_check_size,
        deal_context=deal_context,

        executive_summary=safe_section(ExecutiveSummary, sections.get("executive_summary")),
        management_team=safe_section(ManagementTeam, sections.get("management_team")),
        market_opportunity=safe_section(MarketOpportunity, sections.get("market_opportunity")),
        business_model=safe_section(BusinessModel, sections.get("business_model")),
        product_technology=safe_section(ProductTechnology, sections.get("product_technology")),
        gtm_strategy=safe_section(GTMStrategy, sections.get("gtm_strategy")),
        traction_momentum=safe_section(TractionMomentum, sections.get("traction_momentum")),
        competitive_landscape=safe_section(CompetitiveLandscape, sections.get("competitive_landscape")),
        moat_defensibility=safe_section(MoatDefensibility, sections.get("moat_defensibility")),
        risks_open_questions=safe_section(RisksOpenQuestions, sections.get("risks_open_questions")),

        data_sources_used=list(dict.fromkeys(all_retrieved_sources))  # Deduplicated, preserves retrieval order
    )

    # =========================================================================
    # STEP 2.5: REAL-TIME ENRICHMENT (optional)
    # =========================================================================
    enrichment_results = None
    if use_enrichment:
        if verbose:
            print(f"\nStep 2.5: Running real-time enrichment (external data validation)...")

        try:
            # Create a fresh config to ensure env vars are read at call time
            # (the DEFAULT_ENRICHMENT_CONFIG singleton may have been created
            # before load_dotenv() ran if enrichment.config was imported early)
            config = enrichment_config or EnrichmentConfig()
            if verbose:
                has_gemini = bool(config.gemini_api_key)
                has_rapid = bool(config.rapidapi_key)
                print(f"  [ENRICH] Gemini API key present: {has_gemini}")
                print(f"  [ENRICH] RapidAPI key present: {has_rapid}")
            enrichment_mgr = EnrichmentManager(config=config)

            # Log provider init errors
            if enrichment_mgr.init_errors and verbose:
                for err in enrichment_mgr.init_errors:
                    print(f"  [WARN] Provider: {err}")

            enrichment_results = enrichment_mgr.run(
                memo, verbose=verbose,
                founder_linkedin_urls=founder_linkedin_urls,
                company_linkedin_url=company_linkedin_url,
            )

            # Store enrichment data on the memo for downstream use
            memo.enrichment_data = enrichment_results.model_dump(mode="json")
        except Exception as e:
            if verbose:
                print(f"  [WARN] Enrichment failed (memo still usable without it): {e}")
                traceback.print_exc()
            # Store error info so the enrichment report can show what happened
            memo.enrichment_data = {
                "enrichment_failed": True,
                "error": str(e),
                "error_type": type(e).__name__,
                "providers_used": [],
                "providers_failed": [],
                "founder_verifications": [],
                "competitor_funding": [],
                "company_news": [],
                "patent_landscape": None,
                "sec_filings": [],
                "market_validations": [],
            }
            # Enrichment is best-effort — pipeline continues without it

    # =========================================================================
    # PHASE 2: SYNTHESIS (optional)
    # =========================================================================
    if use_synthesis:
        if verbose:
            print(f"\nStep 3: Running synthesis agent (cross-referencing all sections)...")

        try:
            synthesis = synthesize_memo(
                client=client,
                memo=memo,
                model=model,
                verbose=verbose,
                enrichment_results=enrichment_results,
                token_counter=token_counter,
                memo_mode=memo_mode,
                deal_context=deal_context,
            )
            memo = apply_synthesis(memo, synthesis, verbose=verbose)
        except Exception as e:
            if verbose:
                print(f"  [WARN] Synthesis failed (memo still usable without it): {e}")
            # Memo is still complete from Phase 1 — synthesis is best-effort

    # Deduplicate discrepancies that appear in multiple sections
    memo = deduplicate_discrepancies(memo, verbose=verbose)

    # Ensure all prose text ends with proper punctuation
    memo = _ensure_memo_punctuation(memo)

    if verbose:
        print(f"\n{'='*60}")
        print(f"Memo extraction complete!")
        print(f"  {token_counter.summary()}")
        print(f"{'='*60}")

    return memo



def _strip_citations(text: str) -> str:
    """Remove inline citation markers from text.

    Strips patterns like (diligence research, Rhoic_Market analysis.docx, pg. 2)
    including semicolon-separated multi-citations. Cleans up any double spaces left behind.
    """
    # Match citation blocks: (category, doc.ext, pg. N) or multi-citations with semicolons.
    # Tolerates one level of nested parens (e.g. a duplicate-upload filename like
    # "Alchem8 (1).pdf"), which a plain [^)]* would terminate on prematurely.
    citation_block = re.compile(r'\s*\((?:[^()]|\([^()]*\))*\.\w+(?:[^()]|\([^()]*\))*\)')
    cleaned = citation_block.sub('', text)
    # Clean up double spaces and trailing/leading whitespace
    cleaned = re.sub(r'  +', ' ', cleaned).strip()
    # Clean up orphaned punctuation like ". ." from removed citations at end of sentences
    cleaned = re.sub(r'\.\s*\.', '.', cleaned)
    return cleaned


def _ensure_punctuation(text: str) -> str:
    """Ensure text ends with terminal punctuation. Adds a period if missing."""
    if not text or not text.strip():
        return text
    stripped = text.rstrip()
    # Already ends with punctuation (including citation-style parens)
    if stripped[-1] in '.!?:;)':
        return text
    return stripped + '.'


def _ensure_memo_punctuation(memo):
    """Post-process all memo text fields to ensure sentences end with punctuation."""
    # Sections with string fields that should be proper sentences
    section_attrs = [
        'management_team', 'market_opportunity', 'business_model',
        'product_technology', 'gtm_strategy', 'traction_momentum',
        'competitive_landscape', 'moat_defensibility', 'risks_open_questions',
    ]
    # Fields that contain prose text (skip list fields, enums, names, etc.)
    prose_fields = {
        'summary', 'domain_credibility', 'startup_experience', 'skill_balance',
        'coachability', 'commitment_level', 'customer_pain', 'ideal_customer_profile',
        'wedge_market', 'how_make_money', 'who_pays', 'recurring_vs_onetime',
        'gross_margin_profile', 'product_description', 'technical_breakthrough',
        'proof_it_works', 'problem_relevance', 'manufacturability',
        'first_buyer', 'how_get_in_door', 'channel_strategy', 'sales_cycle_length',
        'accomplishments', 'customers_pilots_revenue', 'third_party_validation',
        'how_customers_solve_today', 'why_meaningfully_better', 'differentiation_type',
        'copy_prevention', 'ip_vs_headstart', 'switching_costs', 'moat_strength_trajectory',
        'what_could_kill',
    }
    for attr in section_attrs:
        section = getattr(memo, attr, None)
        if not section:
            continue
        for field_name in prose_fields:
            val = getattr(section, field_name, None)
            if isinstance(val, str) and val.strip():
                setattr(section, field_name, _ensure_punctuation(val))
        # Also fix list-of-string fields (discrepancies, etc.)
        for list_field in ['discrepancies', 'unproven_assumptions', 'execution_bottlenecks',
                           'team_gaps', 'awards_grants', 'fundraising_history']:
            lst = getattr(section, list_field, None)
            if isinstance(lst, list):
                for i, item in enumerate(lst):
                    if isinstance(item, str) and item.strip():
                        lst[i] = _ensure_punctuation(item)

    # Fix executive summary fields
    es = memo.executive_summary
    if es:
        for f in ['one_liner', 'problem_and_urgency', 'unique_insight', 'why_now', 'traction_summary']:
            val = getattr(es, f, None)
            if isinstance(val, str) and val.strip():
                setattr(es, f, _ensure_punctuation(val))

    return memo


def format_memo_markdown(memo: InvestmentMemo) -> str:
    """Format the memo as readable markdown."""

    # Strip citations from executive summary fields
    es = memo.executive_summary
    es_one_liner = _strip_citations(es.one_liner)
    es_problem = _strip_citations(es.problem_and_urgency)
    es_insight = _strip_citations(es.unique_insight)
    es_why_now = _strip_citations(es.why_now)
    es_traction = _strip_citations(es.traction_summary)
    ms = es.five_ms
    if isinstance(ms, FiveMsSummary):
        ms_mgmt = _strip_citations(ms.management_team)
        ms_market = _strip_citations(ms.market_size)
        ms_model = _strip_citations(ms.model)
        ms_momentum = _strip_citations(ms.momentum)
        ms_moat = _strip_citations(ms.moat)
    else:
        ms_mgmt = ms_market = ms_model = ms_momentum = ms_moat = "[Data unavailable]"

    is_ic_memo = memo.memo_type == "ic_decision"

    if is_ic_memo:
        context_table_md = (
            "\n| | | | |\n"
            "|---|---|---|---|\n"
            f"| **Memo Writer** | {memo.memo_writer or 'Not specified'} | **Date** | {memo.date_prepared} |\n"
            f"| **Company Name** | {memo.company_name} | **Stage** | {memo.stage} |\n"
            f"| **Thesis Theme(s)** | {memo.thesis_theme or 'Not specified'} | **Amount Raising** | {memo.amount_raising or 'Not specified'} |\n"
        )
        deal_context_md = f"\n*Deal Context: {memo.deal_context}*\n" if memo.deal_context else ""
        header_block = f"""## Deal Team Assessment

**Recommendation/Check Size:** {memo.recommendation_check_size or '_______________'}

**Rationale:** _______________
{context_table_md}{deal_context_md}"""
    else:
        header_block = f"""**Prepared:** {memo.date_prepared}
**Sector:** {memo.sector}
**Stage:** {memo.stage}
**Prepared by:** {memo.prepared_by}

---

## Team Assessment

**Recommendation:** _______________

**Rationale:** _______________"""

    md = f"""# Investment Memo: {memo.company_name}

{header_block}

---

## 1. Executive Summary

**One-liner:** {es_one_liner}

**Problem & Urgency:** {es_problem}

**Unique Insight:** {es_insight}

**Why Now:** {es_why_now}

**Traction Summary:** {es_traction}

### The 5 M's at a Glance
| M | Summary |
|---|---------|
| Management | {ms_mgmt} |
| Market | {ms_market} |
| Model | {ms_model} |
| Momentum | {ms_momentum} |
| Moat | {ms_moat} |
"""

    # Inline citations are embedded in the text fields — no separate sources block needed

    # Helper to safely format a list join
    def _safe_join(items, sep=', '):
        if not items:
            return 'N/A'
        return sep.join(str(i) for i in items)

    # Helper to safely get enum value
    def _safe_enum(val):
        if val is None:
            return 'N/A'
        return val.value if hasattr(val, 'value') else str(val)

    # Helper to render EXTERNAL: lines from section summaries in markdown
    def _md_external_lines(text):
        if not text:
            return ''
        lines = []
        for line in text.split('\n'):
            stripped = line.strip()
            if stripped.startswith('EXTERNAL:'):
                content = stripped[len('EXTERNAL:'):].strip()
                # Convert (Source: url) to markdown hyperlink
                import re as _re3
                source_match = _re3.search(r'\(Source:\s*(https?://[^\s)]+)\)\s*$', content)
                if source_match:
                    url = source_match.group(1)
                    content = content[:source_match.start()].strip()
                    lines.append(f"\n> **EXTERNAL:** {content} [(Source)]({url})\n")
                else:
                    lines.append(f"\n> **EXTERNAL:** {content}\n")
        return ''.join(lines)

    # --- Section 2: Management Team ---
    try:
        md += f"""
---

## 2. Management Team

**Domain Credibility:** {memo.management_team.domain_credibility}

**Startup Experience:** {memo.management_team.startup_experience}

**Skill Balance:** {memo.management_team.skill_balance}

**Coachability:** {memo.management_team.coachability}

**Commitment Level:** {memo.management_team.commitment_level}

### Founders
"""
        for founder in memo.management_team.founders:
            md += f"- **{founder.name}** ({founder.title}): {founder.background}\n"

        if memo.management_team.team_gaps:
            md += f"\n**Team Gaps:** {_safe_join(memo.management_team.team_gaps)}\n"

        md += f"\n**Summary:** {memo.management_team.summary}\n"

        if memo.management_team.discrepancies:
            md += "\n#### Source Discrepancies\n"
            for d in memo.management_team.discrepancies:
                md += f"- {d}\n"
        md += _md_external_lines(memo.management_team.summary)
    except Exception as e:
        md += f"\n---\n\n## 2. Management Team\n\n*[Section formatting failed: {e}]*\n"

    # --- Section 3: Market Opportunity ---
    try:
        sizing = memo.market_opportunity.market_sizing
        md += f"""
---

## 3. Market Opportunity

**Customer Pain:** {memo.market_opportunity.customer_pain}

**Ideal Customer Profile:** {memo.market_opportunity.ideal_customer_profile}

**Wedge Market:** {memo.market_opportunity.wedge_market}

### Market Sizing
| Metric | Value |
|--------|-------|
| TAM | {sizing.tam if hasattr(sizing, 'tam') else 'N/A'} |
| SAM | {sizing.sam if hasattr(sizing, 'sam') else 'N/A'} |
| SOM | {sizing.som if hasattr(sizing, 'som') else 'N/A'} |

**Methodology:** {sizing.sizing_methodology if hasattr(sizing, 'sizing_methodology') else 'N/A'}

**Realism Check:** {sizing.realism_check if hasattr(sizing, 'realism_check') else 'N/A'}

**Summary:** {memo.market_opportunity.summary}
"""
        if memo.market_opportunity.discrepancies:
            md += "\n#### Source Discrepancies\n"
            for d in memo.market_opportunity.discrepancies:
                md += f"- {d}\n"
        md += _md_external_lines(memo.market_opportunity.summary)
    except Exception as e:
        md += f"\n---\n\n## 3. Market Opportunity\n\n*[Section formatting failed: {e}]*\n"

    # --- Section 4: Business Model ---
    try:
        md += f"""
---

## 4. Business Model

**How They Make Money:** {memo.business_model.how_make_money}

**Who Pays:** {memo.business_model.who_pays}

**Revenue Type:** {_safe_enum(memo.business_model.revenue_type)}

**Recurring vs One-time:** {memo.business_model.recurring_vs_onetime}

**Gross Margin Profile:** {memo.business_model.gross_margin_profile or 'N/A'}

**Summary:** {memo.business_model.summary}
"""
        if memo.business_model.discrepancies:
            md += "\n#### Source Discrepancies\n"
            for d in memo.business_model.discrepancies:
                md += f"- {d}\n"
        md += _md_external_lines(memo.business_model.summary)
    except Exception as e:
        md += f"\n---\n\n## 4. Business Model\n\n*[Section formatting failed: {e}]*\n"

    # --- Section 4a: Product & Technology ---
    try:
        md += f"""
---

## 4a. Product & Technology

**Product Description:** {memo.product_technology.product_description}

**Technical Breakthrough:** {memo.product_technology.technical_breakthrough}

**Maturity Level:** {_safe_enum(memo.product_technology.maturity_level)}

**Proof It Works:** {memo.product_technology.proof_it_works}

**Problem Relevance:** {memo.product_technology.problem_relevance}

**Manufacturability:** {memo.product_technology.manufacturability}

**Summary:** {memo.product_technology.summary}
"""
        if memo.product_technology.discrepancies:
            md += "\n#### Source Discrepancies\n"
            for d in memo.product_technology.discrepancies:
                md += f"- {d}\n"
        md += _md_external_lines(memo.product_technology.summary)
    except Exception as e:
        md += f"\n---\n\n## 4a. Product & Technology\n\n*[Section formatting failed: {e}]*\n"

    # --- Section 4b: Go-To-Market Strategy ---
    try:
        md += f"""
---

## 4b. Go-To-Market Strategy

**First Buyer:** {memo.gtm_strategy.first_buyer}

**How to Get in Door:** {memo.gtm_strategy.how_get_in_door}

**Channel Strategy:** {memo.gtm_strategy.channel_strategy}

**Sales Cycle Length:** {memo.gtm_strategy.sales_cycle_length or 'N/A'}

**Summary:** {memo.gtm_strategy.summary}
"""
        if memo.gtm_strategy.discrepancies:
            md += "\n#### Source Discrepancies\n"
            for d in memo.gtm_strategy.discrepancies:
                md += f"- {d}\n"
        md += _md_external_lines(memo.gtm_strategy.summary)
    except Exception as e:
        md += f"\n---\n\n## 4b. Go-To-Market Strategy\n\n*[Section formatting failed: {e}]*\n"

    # --- Section 5: Traction & Momentum ---
    try:
        md += f"""
---

## 5. Traction & Momentum

**Accomplishments:** {memo.traction_momentum.accomplishments}

**Customers/Pilots/Revenue:** {memo.traction_momentum.customers_pilots_revenue or 'None yet'}

**Third-Party Validation:** {memo.traction_momentum.third_party_validation or 'N/A'}

**Awards & Grants:** {_safe_join(memo.traction_momentum.awards_grants)}

**Fundraising History:** {_safe_join(memo.traction_momentum.fundraising_history)}

**Summary:** {memo.traction_momentum.summary}
"""
        if memo.traction_momentum.discrepancies:
            md += "\n#### Source Discrepancies\n"
            for d in memo.traction_momentum.discrepancies:
                md += f"- {d}\n"
        md += _md_external_lines(memo.traction_momentum.summary)
    except Exception as e:
        md += f"\n---\n\n## 5. Traction & Momentum\n\n*[Section formatting failed: {e}]*\n"

    # --- Section 5a: Competitive Landscape ---
    try:
        md += f"""
---

## 5a. Competitive Landscape

**How Customers Solve Today:** {memo.competitive_landscape.how_customers_solve_today}

**Why Meaningfully Better:** {memo.competitive_landscape.why_meaningfully_better}

**Differentiation Type:** {memo.competitive_landscape.differentiation_type}

**Summary:** {memo.competitive_landscape.summary}
"""
        if memo.competitive_landscape.discrepancies:
            md += "\n#### Source Discrepancies\n"
            for d in memo.competitive_landscape.discrepancies:
                md += f"- {d}\n"
        md += _md_external_lines(memo.competitive_landscape.summary)
    except Exception as e:
        md += f"\n---\n\n## 5a. Competitive Landscape\n\n*[Section formatting failed: {e}]*\n"

    # --- Section 6: Moat & Defensibility ---
    try:
        md += f"""
---

## 6. Moat & Defensibility

**What Prevents Copying:** {memo.moat_defensibility.copy_prevention}

**IP vs Head Start:** {memo.moat_defensibility.ip_vs_headstart}

**Switching Costs:** {memo.moat_defensibility.switching_costs or 'N/A'}

**Moat Strength Trajectory:** {memo.moat_defensibility.moat_strength_trajectory}

**Summary:** {memo.moat_defensibility.summary}
"""
        if memo.moat_defensibility.discrepancies:
            md += "\n#### Source Discrepancies\n"
            for d in memo.moat_defensibility.discrepancies:
                md += f"- {d}\n"
        md += _md_external_lines(memo.moat_defensibility.summary)
    except Exception as e:
        md += f"\n---\n\n## 6. Moat & Defensibility\n\n*[Section formatting failed: {e}]*\n"

    # --- Section 7: Risks & Open Questions / Key Risks & Mitigants ---
    try:
        section7_heading = "Key Risks & Mitigants" if is_ic_memo else "Risks & Open Questions"
        md += f"""
---

## 7. {section7_heading}

**What Could Kill This:** {memo.risks_open_questions.what_could_kill}

**Unproven Assumptions:** {_safe_join(memo.risks_open_questions.unproven_assumptions)}

**Execution Bottlenecks:** {_safe_join(memo.risks_open_questions.execution_bottlenecks)}
"""
        if is_ic_memo:
            if memo.risks_open_questions.risks:
                md += "\n### Risks & Mitigants\n"
                for risk in memo.risks_open_questions.risks:
                    category_label = risk.category.value.replace('_', ' ').title()
                    md += f"\n- **{category_label}:** {risk.description}"
                    if risk.mitigation:
                        md += f"\n  *Mitigation: {risk.mitigation}*"
            # Diligence is closed for this memo type — no founder questions.
        else:
            md += "\n### Questions for Founders\n"
            if memo.risks_open_questions.questions_for_founders:
                for q in memo.risks_open_questions.questions_for_founders:
                    q_str = str(q)
                    # Topic headers (non-question short strings) render as bold subheaders
                    if not q_str.strip().endswith('?') and len(q_str) < 60:
                        md += f"\n**{q_str}**\n"
                    else:
                        md += f"- {q_str}\n"

        md += f"""
**Summary:** {memo.risks_open_questions.summary}
"""
    except Exception as e:
        md += f"\n---\n\n## 7. Risks & Open Questions\n\n*[Section formatting failed: {e}]*\n"

    # --- Appendix ---
    md += f"""
---

# Appendix

"""

    # I. Cross-Section Analysis
    try:
        if memo.cross_section_issues:
            md += f"""## I. Cross-Section Analysis

*Identified by synthesis agent after comparing all specialist sections side-by-side.*

"""
            for issue in memo.cross_section_issues:
                issue_type = issue.issue_type if hasattr(issue, 'issue_type') else 'unknown'
                type_label = {"contradiction": "CONTRADICTION", "gap": "GAP", "tension": "TENSION"}.get(issue_type, str(issue_type).upper())
                sections_list = issue.sections_involved if hasattr(issue, 'sections_involved') else []
                sections = " / ".join(str(s) for s in sections_list)
                md += f"- **[{type_label}]** ({sections}): {issue.description}\n"
                if hasattr(issue, 'recommendation') and issue.recommendation:
                    md += f"  - *Recommendation:* {issue.recommendation}\n"
    except Exception as e:
        md += f"\n## I. Cross-Section Analysis\n\n*[Formatting failed: {e}]*\n"

    # II. Coherence Assessment
    if memo.synthesis_notes:
        md += f"\n## II. Coherence Assessment\n\n{memo.synthesis_notes}\n"

    return md


def format_memo_docx(memo: InvestmentMemo, output_path: str) -> str:
    """
    Format the memo as a professional Word document.

    Args:
        memo: The InvestmentMemo object
        output_path: Path to save the .docx file

    Returns:
        Path to the saved file
    """
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT

    doc = Document()

    # Set page margins to 1 inch on all sides
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)

    # Set up body text style
    style = doc.styles['Normal']
    style.font.name = 'Avenir Next LT Pro'
    style.font.size = Pt(11)

    # Set up heading styles with Avenir Next LT Pro Demi + olive green
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
    OLIVE_GREEN = RGBColor(0x4F, 0x6D, 0x28)
    CITATION_BLUE = RGBColor(0x1A, 0x55, 0x9E)
    EXTERNAL_PURPLE = RGBColor(0x7B, 0x2D, 0x8B)
    for i in range(4):  # Heading 1, 2, 3, and Title (0)
        heading_style = doc.styles[f'Heading {i}'] if i > 0 else doc.styles['Title']
        heading_style.font.name = 'Avenir Next LT Pro Demi'
        heading_style.font.color.rgb = OLIVE_GREEN
        # Set the font for complex scripts and East Asian text as well
        heading_style.element.rPr.rFonts.set(qn('w:ascii'), 'Avenir Next LT Pro Demi')
        heading_style.element.rPr.rFonts.set(qn('w:hAnsi'), 'Avenir Next LT Pro Demi')

    # === TITLE ===
    title = doc.add_heading(f'Investment Memo: {memo.company_name}', level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    # Ensure title font and color are set
    for run in title.runs:
        run.font.name = 'Avenir Next LT Pro Demi'
        run.font.color.rgb = OLIVE_GREEN

    is_ic_memo = memo.memo_type == "ic_decision"

    # === HEADER INFO (diligence memo only — IC memo uses the table below instead) ===
    if not is_ic_memo:
        header_para = doc.add_paragraph()
        header_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        header_para.add_run(f'Prepared: {memo.date_prepared}\n').bold = False
        header_para.add_run(f'Sector: {memo.sector}\n')
        header_para.add_run(f'Stage: {memo.stage}\n')
        header_para.add_run(f'Prepared by: {memo.prepared_by}')

        doc.add_paragraph()  # Spacer

    # === TEAM ASSESSMENT (blank for human analysts) ===
    ta_heading = doc.add_heading('Deal Team Assessment' if is_ic_memo else 'Team Assessment', level=1)
    for run in ta_heading.runs:
        run.font.name = 'Avenir Next LT Pro Demi'

    rec_para = doc.add_paragraph()
    if is_ic_memo:
        rec_para.add_run('Recommendation/Check Size: ').bold = True
        rec_para.add_run(memo.recommendation_check_size or '_______________')
    else:
        rec_para.add_run('Recommendation: ').bold = True
        rec_para.add_run('_______________')

    rat_para = doc.add_paragraph()
    rat_para.add_run('Rationale: ').bold = True
    rat_para.add_run('_______________')

    # === DEAL CONTEXT TABLE (IC memo only) ===
    if is_ic_memo:
        doc.add_paragraph()  # Spacer

        context_table = doc.add_table(rows=3, cols=4)
        context_table.alignment = WD_TABLE_ALIGNMENT.CENTER
        context_table.style = 'Table Grid'
        rows_data = [
            ("Memo Writer", memo.memo_writer or "Not specified", "Date", str(memo.date_prepared)),
            ("Company Name", memo.company_name, "Stage", memo.stage),
            ("Thesis Theme(s)", memo.thesis_theme or "Not specified", "Amount Raising", memo.amount_raising or "Not specified"),
        ]
        for row, (l1, v1, l2, v2) in zip(context_table.rows, rows_data):
            for cell, text, bold in ((row.cells[0], l1, True), (row.cells[1], v1, False),
                                      (row.cells[2], l2, True), (row.cells[3], v2, False)):
                cell.text = ""
                run = cell.paragraphs[0].add_run(text)
                run.bold = bold
                if bold:
                    shading = OxmlElement('w:shd')
                    shading.set(qn('w:fill'), 'F2F2F2')
                    cell._tc.get_or_add_tcPr().append(shading)

        if memo.deal_context:
            doc.add_paragraph()  # Spacer
            context_para = doc.add_paragraph()
            context_run = context_para.add_run(f'Deal Context: {memo.deal_context}')
            context_run.italic = True
            context_run.font.size = Pt(10)
            context_run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    doc.add_paragraph()  # Spacer

    # === SECTION 1: EXECUTIVE SUMMARY ===
    doc.add_heading('1. Executive Summary', level=1)

    # --- Per-section citation tracker for superscript references ---
    _section_refs = {}  # key: "category, filename" -> ref number
    _section_ref_counter = [0]  # mutable counter in a list for closure access

    def _reset_section_refs():
        """Reset citation tracker for a new section."""
        _section_refs.clear()
        _section_ref_counter[0] = 0

    def _get_ref_number(category: str, filename: str) -> int:
        """Get or assign a reference number for a source. Reuses numbers for same source."""
        key = f"{category}, {filename}"
        if key not in _section_refs:
            _section_ref_counter[0] += 1
            _section_refs[key] = _section_ref_counter[0]
        return _section_refs[key]

    def _render_references():
        """Render the numbered reference list at the end of a section."""
        if not _section_refs:
            return
        doc.add_paragraph()  # spacer
        p = doc.add_paragraph()
        run = p.add_run('Sources')
        run.bold = True
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
        # Sort by ref number
        sorted_refs = sorted(_section_refs.items(), key=lambda x: x[1])
        for ref_label, ref_num in sorted_refs:
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            # Superscript number
            run = p.add_run(f'{ref_num}')
            run.font.superscript = True
            run.font.size = Pt(8)
            run.font.color.rgb = CITATION_BLUE
            # Reference text
            run = p.add_run(f' {ref_label}')
            run.font.size = Pt(9)
            run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    def _add_superscript_ref(paragraph, ref_num):
        """Add a blue superscript reference number to a paragraph."""
        run = paragraph.add_run(str(ref_num))
        run.font.superscript = True
        run.font.color.rgb = CITATION_BLUE
        run.font.size = Pt(8)
        run.underline = False

    def _add_text_with_citations(paragraph, text):
        """Add text to a paragraph, replacing inline citations with superscript numbers.

        Parses patterns like (diligence research, Rhoic_Market analysis.docx, pg. 2)
        and replaces with a blue superscript reference number. Registers each unique
        source in _section_refs for the reference list at the end of the section.
        """
        import re as _re

        # Match full citation blocks including semicolon-separated multi-citations.
        # Tolerates one level of nested parens (e.g. a duplicate-upload filename like
        # "Alchem8 (1).pdf"), which a plain [^)]* would terminate on prematurely,
        # leaving that citation unconverted as raw inline text.
        citation_block_pattern = _re.compile(
            r'\(((?:[^()]|\([^()]*\))*\.\w+(?:[^()]|\([^()]*\))*)\)'
        )
        # Individual citation within a block (split by semicolons)
        single_citation_pattern = _re.compile(
            r'([^,;]+),\s*([^,;]+\.\w+)(?:,\s*pg\.\s*[\d][\d\-]*)?'
        )

        last_end = 0
        for block_match in citation_block_pattern.finditer(text):
            inner = block_match.group(1)
            # Verify this looks like a citation (has at least one comma + file extension)
            if not single_citation_pattern.search(inner):
                continue

            # Parse individual citations (separated by semicolons) and collect ref numbers
            parts = [p.strip() for p in inner.split(';')]
            ref_nums = []
            for part in parts:
                m = single_citation_pattern.match(part.strip())
                if m:
                    category = m.group(1).strip()
                    doc_name = m.group(2).strip()
                    cat_display = category.title()
                    ref_num = _get_ref_number(cat_display, doc_name)
                    if ref_num not in ref_nums:
                        ref_nums.append(ref_num)

            # Peek ahead: if punctuation follows the citation block, place it
            # BEFORE the superscript for formal style ("claim.¹" not "claim¹.")
            cite_end = block_match.end()
            trailing_punct = ''
            if cite_end < len(text) and text[cite_end] in '.,:;!?':
                trailing_punct = text[cite_end]
                cite_end += 1

            # Add text before this citation block (strip trailing space)
            before_text = text[last_end:block_match.start()]
            if before_text:
                paragraph.add_run(before_text.rstrip(' '))

            # Add trailing punctuation BEFORE superscript
            if trailing_punct:
                paragraph.add_run(trailing_punct)

            # Render superscript reference numbers (e.g., ¹·² for multi-citations)
            for i, rn in enumerate(ref_nums):
                if i > 0:
                    run = paragraph.add_run('\u00b7')  # middle dot separator
                    run.font.superscript = True
                    run.font.size = Pt(8)
                    run.font.color.rgb = CITATION_BLUE
                _add_superscript_ref(paragraph, rn)

            last_end = cite_end
            # Skip any trailing space after citation block
            if last_end < len(text) and text[last_end] == ' ':
                last_end += 1

        # Add remaining text after last citation
        if last_end < len(text):
            paragraph.add_run(text[last_end:])

    def add_labeled_para(label, text):
        p = doc.add_paragraph()
        p.add_run(f'{label}: ').bold = True
        text_str = str(text) if text else 'N/A'
        _add_text_with_citations(p, text_str)

    def add_discrepancies(discrepancies_list):
        if discrepancies_list:
            heading = doc.add_heading('Source Discrepancies', level=3)
            for run in heading.runs:
                run.font.color.rgb = RGBColor(0xCC, 0x00, 0x00)  # Red
            for d in discrepancies_list:
                p = doc.add_paragraph(style='List Bullet')
                _add_text_with_citations(p, d)

    def _add_external_line(text, source_url=None):
        """Add an EXTERNAL: prefixed line in bold purple with optional (Source) hyperlink."""
        from docx.oxml.ns import qn as _qn
        from docx.oxml import OxmlElement

        p = doc.add_paragraph()
        # Bold purple "EXTERNAL: " prefix
        run = p.add_run('EXTERNAL: ')
        run.bold = True
        run.font.color.rgb = EXTERNAL_PURPLE

        # Body text in purple
        run = p.add_run(text)
        run.font.color.rgb = EXTERNAL_PURPLE

        # Source hyperlink if URL provided
        if source_url:
            run = p.add_run(' ')
            # Create hyperlink via oxml
            r_id = doc.part.relate_to(
                source_url,
                'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',
                is_external=True
            )
            hyperlink = OxmlElement('w:hyperlink')
            hyperlink.set(_qn('r:id'), r_id)
            new_run = OxmlElement('w:r')
            rPr = OxmlElement('w:rPr')
            c = OxmlElement('w:color')
            c.set(_qn('w:val'), '7B2D8B')
            rPr.append(c)
            u = OxmlElement('w:u')
            u.set(_qn('w:val'), 'single')
            rPr.append(u)
            b = OxmlElement('w:b')
            rPr.append(b)
            new_run.append(rPr)
            new_run_text = OxmlElement('w:t')
            new_run_text.text = '(Source)'
            new_run.append(new_run_text)
            hyperlink.append(new_run)
            p._element.append(hyperlink)

    def _render_external_lines(text):
        """Scan a text field for EXTERNAL: lines and render them in bold purple."""
        if not text:
            return
        for line in text.split('\n'):
            stripped = line.strip()
            if stripped.startswith('EXTERNAL:'):
                content = stripped[len('EXTERNAL:'):].strip()
                # Extract (Source: url) if present
                source_url = None
                import re as _re2
                source_match = _re2.search(r'\(Source:\s*(https?://[^\s)]+)\)\s*$', content)
                if source_match:
                    source_url = source_match.group(1)
                    content = content[:source_match.start()].strip()
                _add_external_line(content, source_url)

    # Executive summary: strip citations for a clean, concise overview
    add_labeled_para('One-liner', _strip_citations(memo.executive_summary.one_liner))
    add_labeled_para('Problem & Urgency', _strip_citations(memo.executive_summary.problem_and_urgency))
    add_labeled_para('Unique Insight', _strip_citations(memo.executive_summary.unique_insight))
    add_labeled_para('Why Now', _strip_citations(memo.executive_summary.why_now))
    add_labeled_para('Traction Summary', _strip_citations(memo.executive_summary.traction_summary))

    # 5 M's Table - start on new page
    doc.add_page_break()
    doc.add_heading("The 5 M's at a Glance", level=2)
    table = doc.add_table(rows=6, cols=2)
    table.style = 'Table Grid'

    # Set column widths by setting width on each cell: 1.1 inches, 5.4 inches
    for row in table.rows:
        row.cells[0].width = Inches(1.1)
        row.cells[1].width = Inches(5.4)

    # Header row
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'M'
    hdr_cells[1].text = 'Summary'
    for cell in hdr_cells:
        cell.paragraphs[0].runs[0].bold = True

    five_ms = memo.executive_summary.five_ms
    if isinstance(five_ms, FiveMsSummary):
        ms_data = [
            ('Management', _strip_citations(five_ms.management_team)),
            ('Market', _strip_citations(five_ms.market_size)),
            ('Model', _strip_citations(five_ms.model)),
            ('Momentum', _strip_citations(five_ms.momentum)),
            ('Moat', _strip_citations(five_ms.moat)),
        ]
    else:
        ms_data = [
            ('Management', 'N/A'), ('Market', 'N/A'), ('Model', 'N/A'),
            ('Momentum', 'N/A'), ('Moat', 'N/A'),
        ]
    for i, (m_name, m_value) in enumerate(ms_data, start=1):
        table.rows[i].cells[0].text = m_name
        # Use citation-aware rendering for cell text
        cell_para = table.rows[i].cells[1].paragraphs[0]
        cell_para.clear()
        _add_text_with_citations(cell_para, str(m_value) if m_value else 'N/A')

    # Inline citations are embedded in the text fields — no separate sources block needed

    # Helper to safely get enum value
    def _safe_enum_docx(val):
        if val is None:
            return 'N/A'
        return val.value if hasattr(val, 'value') else str(val)

    # Helper to safely join list items
    def _safe_join_docx(items, sep=', '):
        if not items:
            return 'N/A'
        return sep.join(str(i) for i in items)

    def _section_failed(title, error):
        doc.add_heading(title, level=1)
        doc.add_paragraph(f'[Section formatting failed: {error}]')

    # === SECTION 2: MANAGEMENT TEAM ===
    try:
        _reset_section_refs()
        doc.add_heading('2. Management Team', level=1)
        add_labeled_para('Domain Credibility', memo.management_team.domain_credibility)
        add_labeled_para('Startup Experience', memo.management_team.startup_experience)
        add_labeled_para('Skill Balance', memo.management_team.skill_balance)
        add_labeled_para('Coachability', memo.management_team.coachability)
        add_labeled_para('Commitment Level', memo.management_team.commitment_level)
        doc.add_heading('Founders', level=2)
        for founder in memo.management_team.founders:
            p = doc.add_paragraph(style='List Bullet')
            p.add_run(f'{founder.name}').bold = True
            _add_text_with_citations(p, f' ({founder.title}): {founder.background}')
        if memo.management_team.team_gaps:
            add_labeled_para('Team Gaps', _safe_join_docx(memo.management_team.team_gaps))
        add_labeled_para('Summary', memo.management_team.summary)
        add_discrepancies(memo.management_team.discrepancies)
        _render_external_lines(memo.management_team.summary)
        _render_references()
    except Exception as e:
        _section_failed('2. Management Team', e)

    # === SECTION 3: MARKET OPPORTUNITY ===
    try:
        _reset_section_refs()
        doc.add_heading('3. Market Opportunity', level=1)
        add_labeled_para('Customer Pain', memo.market_opportunity.customer_pain)
        add_labeled_para('Ideal Customer Profile', memo.market_opportunity.ideal_customer_profile)
        add_labeled_para('Wedge Market', memo.market_opportunity.wedge_market)
        doc.add_heading('Market Sizing', level=2)
        mkt_table = doc.add_table(rows=4, cols=2)
        mkt_table.style = 'Table Grid'
        mkt_hdr = mkt_table.rows[0].cells
        mkt_hdr[0].text = 'Metric'
        mkt_hdr[1].text = 'Value'
        for cell in mkt_hdr:
            cell.paragraphs[0].runs[0].bold = True
        for row in mkt_table.rows:
            row.cells[0].width = Inches(1)
            row.cells[1].width = Inches(5.65)
        sizing = memo.market_opportunity.market_sizing
        mkt_data = [
            ('TAM', sizing.tam if hasattr(sizing, 'tam') else None),
            ('SAM', sizing.sam if hasattr(sizing, 'sam') else None),
            ('SOM', sizing.som if hasattr(sizing, 'som') else None),
        ]
        for i, (metric, value) in enumerate(mkt_data, start=1):
            mkt_table.rows[i].cells[0].text = metric
            cell_para = mkt_table.rows[i].cells[1].paragraphs[0]
            cell_para.clear()
            _add_text_with_citations(cell_para, str(value) if value else 'N/A')
        doc.add_paragraph()
        add_labeled_para('Methodology', sizing.sizing_methodology if hasattr(sizing, 'sizing_methodology') else None)
        add_labeled_para('Realism Check', sizing.realism_check if hasattr(sizing, 'realism_check') else None)
        add_labeled_para('Summary', memo.market_opportunity.summary)
        add_discrepancies(memo.market_opportunity.discrepancies)
        _render_external_lines(memo.market_opportunity.summary)
        _render_references()
    except Exception as e:
        _section_failed('3. Market Opportunity', e)

    # === SECTION 4: BUSINESS MODEL ===
    try:
        _reset_section_refs()
        doc.add_heading('4. Business Model', level=1)
        add_labeled_para('How They Make Money', memo.business_model.how_make_money)
        add_labeled_para('Who Pays', memo.business_model.who_pays)
        add_labeled_para('Revenue Type', _safe_enum_docx(memo.business_model.revenue_type))
        add_labeled_para('Recurring vs One-time', memo.business_model.recurring_vs_onetime)
        add_labeled_para('Gross Margin Profile', memo.business_model.gross_margin_profile)
        add_labeled_para('Summary', memo.business_model.summary)
        add_discrepancies(memo.business_model.discrepancies)
        _render_external_lines(memo.business_model.summary)
        _render_references()
    except Exception as e:
        _section_failed('4. Business Model', e)

    # === SECTION 4a: PRODUCT & TECHNOLOGY ===
    try:
        _reset_section_refs()
        doc.add_heading('4a. Product & Technology', level=1)
        add_labeled_para('Product Description', memo.product_technology.product_description)
        add_labeled_para('Technical Breakthrough', memo.product_technology.technical_breakthrough)
        add_labeled_para('Maturity Level', _safe_enum_docx(memo.product_technology.maturity_level))
        add_labeled_para('Proof It Works', memo.product_technology.proof_it_works)
        add_labeled_para('Problem Relevance', memo.product_technology.problem_relevance)
        add_labeled_para('Manufacturability', memo.product_technology.manufacturability)
        add_labeled_para('Summary', memo.product_technology.summary)
        add_discrepancies(memo.product_technology.discrepancies)
        _render_external_lines(memo.product_technology.summary)
        _render_references()
    except Exception as e:
        _section_failed('4a. Product & Technology', e)

    # === SECTION 4b: GO-TO-MARKET ===
    try:
        _reset_section_refs()
        doc.add_heading('4b. Go-To-Market Strategy', level=1)
        add_labeled_para('First Buyer', memo.gtm_strategy.first_buyer)
        add_labeled_para('How to Get in Door', memo.gtm_strategy.how_get_in_door)
        add_labeled_para('Channel Strategy', memo.gtm_strategy.channel_strategy)
        add_labeled_para('Sales Cycle Length', memo.gtm_strategy.sales_cycle_length)
        add_labeled_para('Summary', memo.gtm_strategy.summary)
        add_discrepancies(memo.gtm_strategy.discrepancies)
        _render_external_lines(memo.gtm_strategy.summary)
        _render_references()
    except Exception as e:
        _section_failed('4b. Go-To-Market Strategy', e)

    # === SECTION 5: TRACTION & MOMENTUM ===
    try:
        _reset_section_refs()
        doc.add_heading('5. Traction & Momentum', level=1)
        add_labeled_para('Accomplishments', memo.traction_momentum.accomplishments)
        add_labeled_para('Customers/Pilots/Revenue', memo.traction_momentum.customers_pilots_revenue or 'None yet')
        add_labeled_para('Third-Party Validation', memo.traction_momentum.third_party_validation)
        if memo.traction_momentum.awards_grants:
            add_labeled_para('Awards & Grants', _safe_join_docx(memo.traction_momentum.awards_grants))
        if memo.traction_momentum.fundraising_history:
            add_labeled_para('Fundraising History', _safe_join_docx(memo.traction_momentum.fundraising_history))
        add_labeled_para('Summary', memo.traction_momentum.summary)
        add_discrepancies(memo.traction_momentum.discrepancies)
        _render_external_lines(memo.traction_momentum.summary)
        _render_references()
    except Exception as e:
        _section_failed('5. Traction & Momentum', e)

    # === SECTION 5a: COMPETITIVE LANDSCAPE ===
    try:
        _reset_section_refs()
        doc.add_heading('5a. Competitive Landscape', level=1)
        add_labeled_para('How Customers Solve Today', memo.competitive_landscape.how_customers_solve_today)
        add_labeled_para('Why Meaningfully Better', memo.competitive_landscape.why_meaningfully_better)
        add_labeled_para('Differentiation Type', memo.competitive_landscape.differentiation_type)
        add_labeled_para('Summary', memo.competitive_landscape.summary)
        add_discrepancies(memo.competitive_landscape.discrepancies)
        _render_external_lines(memo.competitive_landscape.summary)
        _render_references()
    except Exception as e:
        _section_failed('5a. Competitive Landscape', e)

    # === SECTION 6: MOAT & DEFENSIBILITY ===
    try:
        _reset_section_refs()
        doc.add_heading('6. Moat & Defensibility', level=1)
        add_labeled_para('What Prevents Copying', memo.moat_defensibility.copy_prevention)
        add_labeled_para('IP vs Head Start', memo.moat_defensibility.ip_vs_headstart)
        add_labeled_para('Switching Costs', memo.moat_defensibility.switching_costs)
        add_labeled_para('Moat Strength Trajectory', memo.moat_defensibility.moat_strength_trajectory)
        add_labeled_para('Summary', memo.moat_defensibility.summary)
        add_discrepancies(memo.moat_defensibility.discrepancies)
        _render_external_lines(memo.moat_defensibility.summary)
        _render_references()
    except Exception as e:
        _section_failed('6. Moat & Defensibility', e)

    # === SECTION 7: RISKS & OPEN QUESTIONS / KEY RISKS & MITIGANTS ===
    try:
        _reset_section_refs()
        doc.add_heading('7. Key Risks & Mitigants' if is_ic_memo else '7. Risks & Open Questions', level=1)
        add_labeled_para('What Could Kill This', memo.risks_open_questions.what_could_kill)
        if memo.risks_open_questions.unproven_assumptions:
            add_labeled_para('Unproven Assumptions', _safe_join_docx(memo.risks_open_questions.unproven_assumptions))
        if memo.risks_open_questions.execution_bottlenecks:
            add_labeled_para('Execution Bottlenecks', _safe_join_docx(memo.risks_open_questions.execution_bottlenecks))
        if is_ic_memo:
            if memo.risks_open_questions.risks:
                doc.add_heading('Risks & Mitigants', level=2)
                for risk in memo.risks_open_questions.risks:
                    p = doc.add_paragraph(style='List Bullet')
                    category_label = risk.category.value.replace('_', ' ').title()
                    p.add_run(f'{category_label}: ').bold = True
                    _add_text_with_citations(p, risk.description)
                    if risk.mitigation:
                        mit_p = doc.add_paragraph()
                        mit_run = mit_p.add_run('Mitigation: ')
                        mit_run.italic = True
                        mit_run.bold = True
                        mit_text_run = mit_p.add_run(risk.mitigation)
                        mit_text_run.italic = True
            # Diligence is closed for this memo type — no founder questions.
        elif memo.risks_open_questions.questions_for_founders:
            doc.add_heading('Questions for Founders', level=2)
            for q in memo.risks_open_questions.questions_for_founders:
                q_str = str(q)
                # Detect topic headers (lines without '?' that act as group labels)
                if not q_str.strip().endswith('?') and len(q_str) < 60:
                    h = doc.add_heading(q_str, level=3)
                    for run in h.runs:
                        run.font.size = Pt(12)
                else:
                    p = doc.add_paragraph(style='List Bullet')
                    _add_text_with_citations(p, q_str)
        add_labeled_para('Summary', memo.risks_open_questions.summary)
        _render_references()
    except Exception as e:
        _section_failed('7. Risks & Open Questions', e)

    # === APPENDIX ===
    doc.add_page_break()
    appendix_heading = doc.add_paragraph()
    run = appendix_heading.add_run('Appendix')
    run.font.size = Pt(18)
    run.font.color.rgb = OLIVE_GREEN
    run.bold = True

    # --- I. Cross-Section Analysis ---
    try:
        if memo.cross_section_issues:
            doc.add_heading('I. Cross-Section Analysis', level=1)
            p = doc.add_paragraph()
            run = p.add_run('Identified by synthesis agent after comparing all specialist sections side-by-side.')
            run.italic = True

            for issue in memo.cross_section_issues:
                issue_type = issue.issue_type if hasattr(issue, 'issue_type') else 'unknown'
                type_label = {"contradiction": "CONTRADICTION", "gap": "GAP", "tension": "TENSION"}.get(issue_type, str(issue_type).upper())
                sections_list = issue.sections_involved if hasattr(issue, 'sections_involved') else []
                sections_str = " / ".join(str(s) for s in sections_list)

                p = doc.add_paragraph(style='List Bullet')
                p.add_run(f'[{type_label}] ').bold = True
                p.add_run(f'({sections_str}): {issue.description}')

                if hasattr(issue, 'recommendation') and issue.recommendation:
                    rec_p = doc.add_paragraph()
                    rec_p.paragraph_format.left_indent = Inches(0.5)
                    run = rec_p.add_run(f'Recommendation: {issue.recommendation}')
                    run.italic = True
    except Exception as e:
        _section_failed('I. Cross-Section Analysis', e)

    # --- II. Coherence Assessment ---
    if memo.synthesis_notes:
        doc.add_page_break()
        doc.add_heading('II. Coherence Assessment', level=1)
        doc.add_paragraph(str(memo.synthesis_notes))

    # Save the document
    doc.save(output_path)
    return output_path


# =============================================================================
# COMPANION FILE FORMATTERS
# =============================================================================

class _CitationFootnoter:
    """
    Converts inline (category, Document Name, pg. X) citations into blue
    superscript footnote references with a single combined numbered source
    list, for documents (like the short-form brief) that render outside
    format_memo_docx's per-section closures. Mirrors that function's citation
    logic (see _add_text_with_citations there) but keeps its own instance
    state so callers don't share reference numbering.
    """

    _CITATION_BLOCK_RE = re.compile(
        r'\(((?:[^()]|\([^()]*\))*\.\w+(?:[^()]|\([^()]*\))*)\)'
    )
    _SINGLE_CITATION_RE = re.compile(
        r'([^,;]+),\s*([^,;]+\.\w+)(?:,\s*pg\.\s*[\d][\d\-]*)?'
    )

    def __init__(self):
        self._refs: dict[str, int] = {}  # "category, filename" -> ref number

    def _get_ref_number(self, category: str, filename: str) -> int:
        key = f"{category}, {filename}"
        if key not in self._refs:
            self._refs[key] = len(self._refs) + 1
        return self._refs[key]

    def add_text(self, paragraph, text: str):
        """Add text to a paragraph, replacing inline citations with superscript numbers."""
        from docx.shared import Pt, RGBColor
        citation_blue = RGBColor(0x1A, 0x55, 0x9E)

        last_end = 0
        for block_match in self._CITATION_BLOCK_RE.finditer(text):
            inner = block_match.group(1)
            if not self._SINGLE_CITATION_RE.search(inner):
                continue

            parts = [p.strip() for p in inner.split(';')]
            ref_nums = []
            for part in parts:
                m = self._SINGLE_CITATION_RE.match(part.strip())
                if m:
                    category = m.group(1).strip()
                    doc_name = m.group(2).strip()
                    ref_num = self._get_ref_number(category.title(), doc_name)
                    if ref_num not in ref_nums:
                        ref_nums.append(ref_num)

            cite_end = block_match.end()
            trailing_punct = ''
            if cite_end < len(text) and text[cite_end] in '.,:;!?':
                trailing_punct = text[cite_end]
                cite_end += 1

            before_text = text[last_end:block_match.start()]
            if before_text:
                paragraph.add_run(before_text.rstrip(' '))

            if trailing_punct:
                paragraph.add_run(trailing_punct)

            for i, rn in enumerate(ref_nums):
                if i > 0:
                    run = paragraph.add_run('·')
                    run.font.superscript = True
                    run.font.size = Pt(8)
                    run.font.color.rgb = citation_blue
                run = paragraph.add_run(str(rn))
                run.font.superscript = True
                run.font.color.rgb = citation_blue
                run.font.size = Pt(8)
                run.underline = False

            last_end = cite_end
            if last_end < len(text) and text[last_end] == ' ':
                last_end += 1

        if last_end < len(text):
            paragraph.add_run(text[last_end:])

    def render_references(self, doc):
        """Render a single combined numbered source list for the whole document."""
        if not self._refs:
            return
        from docx.shared import Pt, RGBColor
        citation_blue = RGBColor(0x1A, 0x55, 0x9E)
        gray = RGBColor(0x66, 0x66, 0x66)

        doc.add_paragraph()
        p = doc.add_paragraph()
        run = p.add_run('Sources')
        run.bold = True
        run.font.size = Pt(9)
        run.font.color.rgb = gray
        for ref_label, ref_num in sorted(self._refs.items(), key=lambda x: x[1]):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            run = p.add_run(str(ref_num))
            run.font.superscript = True
            run.font.size = Pt(8)
            run.font.color.rgb = citation_blue
            run = p.add_run(f' {ref_label}')
            run.font.size = Pt(9)
            run.font.color.rgb = gray


def format_short_form_docx(short_form: ShortFormMemo, company_name: str, output_path: str,
                            memo: Optional[InvestmentMemo] = None) -> str:
    """
    Format the short form memo as a professional Word document.

    Args:
        short_form: The ShortFormMemo from LLM condensation
        company_name: Company name for the title
        output_path: Path to save the .docx file
        memo: The parent InvestmentMemo, if available -- used to render the
            IC-mode "Deal Team Assessment" header (deal parameter table,
            Recommendation/Check Size, Rationale, Deal Context) at the top.
            Optional so this stays backward-compatible for any other caller.

    Returns:
        Path to the saved file
    """
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    doc = Document()
    footnoter = _CitationFootnoter()
    is_ic_memo = memo is not None and memo.memo_type == "ic_decision"

    OLIVE_GREEN = RGBColor(0x4F, 0x6D, 0x28)

    # Page margins
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)

    # Styles — ensure all body text is 11pt
    style = doc.styles['Normal']
    style.font.name = 'Avenir Next LT Pro'
    style.font.size = Pt(11)

    # Ensure List Bullet style also uses 11pt
    try:
        bullet_style = doc.styles['List Bullet']
        bullet_style.font.name = 'Avenir Next LT Pro'
        bullet_style.font.size = Pt(11)
    except KeyError:
        pass

    # Heading styles: all 11pt except Title (kept larger for "Investment Brief")
    for i in range(4):
        hs = doc.styles[f'Heading {i}'] if i > 0 else doc.styles['Title']
        hs.font.name = 'Avenir Next LT Pro Demi'
        hs.font.color.rgb = OLIVE_GREEN
        hs.element.rPr.rFonts.set(qn('w:ascii'), 'Avenir Next LT Pro Demi')
        hs.element.rPr.rFonts.set(qn('w:hAnsi'), 'Avenir Next LT Pro Demi')
        if i > 0:
            hs.font.size = Pt(11)

    # Title (only element that stays larger than 11pt)
    title = doc.add_heading(f'Investment Brief: {company_name}', level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in title.runs:
        run.font.name = 'Avenir Next LT Pro Demi'
        run.font.color.rgb = OLIVE_GREEN

    # Subtitle
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run('Short Form \u2014 Brief Summary')
    run.italic = True
    run.font.size = Pt(11)
    subtitle.add_run(f'\nPrepared: {short_form.date_prepared}')

    doc.add_paragraph()  # Spacer

    # Deal header — mirrors the full memo's title page (same table/labels), so a
    # reader flipping between the two documents sees the same deal identified the
    # same way. Order here: heading, table, then the ask (recommendation/rationale),
    # then deal context — all before Company Snapshot.
    if is_ic_memo:
        dta_heading = doc.add_heading('Deal Team Assessment', level=1)
        for run in dta_heading.runs:
            run.font.name = 'Avenir Next LT Pro Demi'

        context_table = doc.add_table(rows=3, cols=4)
        context_table.alignment = WD_TABLE_ALIGNMENT.CENTER
        context_table.style = 'Table Grid'
        rows_data = [
            ("Memo Writer", memo.memo_writer or "Not specified", "Date", str(memo.date_prepared)),
            ("Company Name", memo.company_name, "Stage", memo.stage),
            ("Thesis Theme(s)", memo.thesis_theme or "Not specified", "Amount Raising", memo.amount_raising or "Not specified"),
        ]
        for row, (l1, v1, l2, v2) in zip(context_table.rows, rows_data):
            for cell, text, bold in ((row.cells[0], l1, True), (row.cells[1], v1, False),
                                      (row.cells[2], l2, True), (row.cells[3], v2, False)):
                cell.text = ""
                run = cell.paragraphs[0].add_run(text)
                run.bold = bold
                if bold:
                    shading = OxmlElement('w:shd')
                    shading.set(qn('w:fill'), 'F2F2F2')
                    cell._tc.get_or_add_tcPr().append(shading)

        doc.add_paragraph()  # Spacer

        rec_para = doc.add_paragraph()
        rec_para.add_run('Recommendation/Check Size: ').bold = True
        rec_para.add_run(memo.recommendation_check_size or '_______________')

        rat_para = doc.add_paragraph()
        rat_para.add_run('Rationale: ').bold = True
        rat_para.add_run('_______________')

        if memo.deal_context:
            context_para = doc.add_paragraph()
            context_run = context_para.add_run(f'Deal Context: {memo.deal_context}')
            context_run.italic = True
            context_run.font.size = Pt(10)
            context_run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

        doc.add_paragraph()  # Spacer

    def _add_paragraph_with_bold(text):
        """Add a paragraph, converting **bold** markers to bold formatting and
        inline (category, Document Name, pg. X) citations to footnote refs."""
        import re as _re
        p = doc.add_paragraph()
        bold_pattern = _re.compile(r'\*\*(.+?)\*\*')
        last_end = 0
        for m in bold_pattern.finditer(text):
            # Add text before the bold marker (citation-aware)
            if m.start() > last_end:
                footnoter.add_text(p, text[last_end:m.start()])
            # Add the bold text
            run = p.add_run(m.group(1))
            run.bold = True
            last_end = m.end()
        # Add remaining text (citation-aware)
        if last_end < len(text):
            footnoter.add_text(p, text[last_end:])
        return p

    def _render_section_content(content):
        """Render a ShortFormSection content block with bold marker support."""
        for para_text in content.split('\n\n'):
            text = para_text.strip()
            if not text:
                continue
            # Handle single-newline separated bullet lists within a block
            lines = text.split('\n')
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                if line.startswith(('- ', '• ', '– ')):
                    # Render as bullet with bold + citation support
                    p = doc.add_paragraph(style='List Bullet')
                    import re as _re
                    bullet_text = line.lstrip('-•– ').strip()
                    bold_pattern = _re.compile(r'\*\*(.+?)\*\*')
                    last_end = 0
                    for m in bold_pattern.finditer(bullet_text):
                        if m.start() > last_end:
                            footnoter.add_text(p, bullet_text[last_end:m.start()])
                        run = p.add_run(m.group(1))
                        run.bold = True
                        last_end = m.end()
                    if last_end < len(bullet_text):
                        footnoter.add_text(p, bullet_text[last_end:])
                elif len(lines) > 1 and line.startswith(('1', '2', '3', '4', '5', '6', '7', '8', '9')):
                    # Numbered list item
                    _add_paragraph_with_bold(line)
                else:
                    _add_paragraph_with_bold(line)

    # Company Snapshot
    doc.add_heading('Company Snapshot', level=1)
    for para_text in short_form.company_snapshot.split('\n\n'):
        if para_text.strip():
            _add_paragraph_with_bold(para_text.strip())

    # Page break — 5 M's start on page 2
    doc.add_page_break()

    # 5 M's Table
    doc.add_heading("The 5 M\u2019s at a Glance", level=2)
    table = doc.add_table(rows=6, cols=2)
    table.style = 'Table Grid'
    for row in table.rows:
        row.cells[0].width = Inches(1.25)
        row.cells[1].width = Inches(5.25)

    hdr = table.rows[0].cells
    hdr[0].text = 'M'
    hdr[1].text = 'Summary'
    for cell in hdr:
        cell.paragraphs[0].runs[0].bold = True

    ms = short_form.five_ms_summary
    if isinstance(ms, FiveMsSummary):
        ms_data = [
            ('Management', ms.management_team),
            ('Market', ms.market_size),
            ('Model', ms.model),
            ('Momentum', ms.momentum),
            ('Moat', ms.moat),
        ]
    else:
        ms_data = [('Management', 'N/A'), ('Market', 'N/A'), ('Model', 'N/A'),
                    ('Momentum', 'N/A'), ('Moat', 'N/A')]

    for i, (name, value) in enumerate(ms_data, start=1):
        table.rows[i].cells[0].text = name
        table.rows[i].cells[1].text = str(value) if value else 'N/A'

    # Strengths
    doc.add_heading(short_form.strengths.heading, level=1)
    _render_section_content(short_form.strengths.content)

    # Concerns — diligence mode only. IC decision memos skip this section entirely:
    # a separate "what concerns us" list is redundant once the fund has already
    # decided to invest — those risks belong in Key Risks & Mitigants below instead.
    if not is_ic_memo and short_form.concerns is not None:
        doc.add_heading(short_form.concerns.heading, level=1)
        _render_section_content(short_form.concerns.content)

    # Market Position
    doc.add_heading(short_form.market_position.heading, level=1)
    _render_section_content(short_form.market_position.content)

    # Page break before the final section — diligence mode only. IC mode's final
    # section (Key Risks & Mitigants) flows directly from Market Position with no
    # break, since there's no "Concerns" section above it pushing the page count up.
    if not is_ic_memo:
        doc.add_page_break()

    # Next Steps (diligence mode) / Key Risks & Mitigants (IC mode — see next_steps
    # field docstring in schemas.py)
    doc.add_heading(short_form.next_steps.heading, level=1)
    _render_section_content(short_form.next_steps.content)

    # Investment Signal
    doc.add_paragraph()  # Spacer
    signal_para = doc.add_paragraph()
    run = signal_para.add_run('Investment Signal: ')
    run.bold = True
    run.font.color.rgb = OLIVE_GREEN
    run = signal_para.add_run(short_form.investment_signal)
    run.italic = True

    footnoter.render_references(doc)

    doc.save(output_path)
    return output_path


def format_discrepancy_tracker_docx(memo: InvestmentMemo, output_path: str) -> str:
    """
    Generate a standalone discrepancy tracking DOCX from the memo.

    Collects all section-level discrepancies, cross-section issues,
    and enrichment discrepancies into one document.

    Args:
        memo: The fully synthesized InvestmentMemo
        output_path: Path to save the .docx file

    Returns:
        Path to the saved file
    """
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml.ns import qn

    doc = Document()

    OLIVE_GREEN = RGBColor(0x4F, 0x6D, 0x28)
    DISCREPANCY_RED = RGBColor(0xCC, 0x00, 0x00)

    # Page margins
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)

    # Styles
    style = doc.styles['Normal']
    style.font.name = 'Avenir Next LT Pro'
    style.font.size = Pt(11)

    for i in range(4):
        hs = doc.styles[f'Heading {i}'] if i > 0 else doc.styles['Title']
        hs.font.name = 'Avenir Next LT Pro Demi'
        hs.font.color.rgb = OLIVE_GREEN
        hs.element.rPr.rFonts.set(qn('w:ascii'), 'Avenir Next LT Pro Demi')
        hs.element.rPr.rFonts.set(qn('w:hAnsi'), 'Avenir Next LT Pro Demi')

    # Title
    title = doc.add_heading(f'Discrepancy Report: {memo.company_name}', level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in title.runs:
        run.font.name = 'Avenir Next LT Pro Demi'
        run.font.color.rgb = OLIVE_GREEN

    # Tagline
    tagline_para = doc.add_paragraph()
    tagline_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    tagline_run = tagline_para.add_run('A summary of where the story doesn\u2019t add up')
    tagline_run.italic = True
    tagline_para.paragraph_format.space_after = Pt(4)

    header_para = doc.add_paragraph()
    header_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    header_para.add_run(f'Prepared: {memo.date_prepared}\n')
    header_para.add_run(f'Prepared by: {memo.prepared_by}')

    doc.add_paragraph()  # Spacer

    # --- Pre-compute all counts for the executive framing ---
    section_map = [
        ('Management Team', memo.management_team),
        ('Market Opportunity', memo.market_opportunity),
        ('Business Model', memo.business_model),
        ('Product & Technology', memo.product_technology),
        ('Go-To-Market Strategy', memo.gtm_strategy),
        ('Traction & Momentum', memo.traction_momentum),
        ('Competitive Landscape', memo.competitive_landscape),
        ('Moat & Defensibility', memo.moat_defensibility),
    ]

    _pre_section_counts = {}
    for _sname, _sobj in section_map:
        _d = getattr(_sobj, 'discrepancies', None) or []
        if _d:
            _pre_section_counts[_sname] = len(_d)

    _pre_cross_count = len(memo.cross_section_issues) if memo.cross_section_issues else 0

    _pre_enrichment_count = 0
    if memo.enrichment_data:
        for fv in memo.enrichment_data.get('founder_verifications', []):
            _pre_enrichment_count += len(fv.get('discrepancies_with_memo', []))
        for mv in memo.enrichment_data.get('market_validations', []):
            if mv.get('supports_memo') is False:
                _pre_enrichment_count += 1

    _pre_sec_total = sum(_pre_section_counts.values())
    _pre_total = _pre_sec_total + _pre_cross_count + _pre_enrichment_count

    # Build count description
    _count_parts = []
    if _pre_sec_total:
        _count_parts.append(f"{_pre_sec_total} section-level {'discrepancy' if _pre_sec_total == 1 else 'discrepancies'}")
    if _pre_cross_count:
        _count_parts.append(f"{_pre_cross_count} cross-section {'issue' if _pre_cross_count == 1 else 'issues'}")
    if _pre_enrichment_count:
        _count_parts.append(f"{_pre_enrichment_count} enrichment {'discrepancy' if _pre_enrichment_count == 1 else 'discrepancies'}")

    if len(_count_parts) > 1:
        _count_str = ', '.join(_count_parts[:-1]) + f' and {_count_parts[-1]}'
    elif _count_parts:
        _count_str = _count_parts[0]
    else:
        _count_str = None

    # Identify dominant theme from cross-section issues and top sections
    _type_counts = {}
    _section_freq = {}
    for _issue in (memo.cross_section_issues or []):
        _t = getattr(_issue, 'issue_type', None)
        if _t:
            _type_counts[_t] = _type_counts.get(_t, 0) + 1
        for _s in (getattr(_issue, 'sections_involved', None) or []):
            _section_freq[str(_s)] = _section_freq.get(str(_s), 0) + 1

    _dominant_type = max(_type_counts, key=_type_counts.get) if _type_counts else None
    _top_sec_disc = sorted(_pre_section_counts.items(), key=lambda x: -x[1])[:2]
    _top_cross_secs = sorted(_section_freq.items(), key=lambda x: -x[1])[:2]

    _theme_parts = []
    if _top_sec_disc:
        _sec_names = ' and '.join(s for s, _ in _top_sec_disc)
        _theme_parts.append(f"issues cluster most heavily around {_sec_names}")
    if _dominant_type and _type_counts.get(_dominant_type, 0) > 1:
        _type_label = {"contradiction": "direct contradictions between source materials", "tension": "unresolved tensions between sections", "gap": "analytical gaps where risks were not fully carried through"}.get(_dominant_type, _dominant_type + "s")
        _theme_parts.append(f"the cross-section analysis is dominated by {_type_label}")
    if _top_cross_secs and not _top_sec_disc:
        _cs_names = ' and '.join(s for s, _ in _top_cross_secs)
        _theme_parts.append(f"with {_cs_names} appearing most frequently in cross-section comparisons")

    if _pre_total == 0:
        _framing_text = (
            f"This report evaluates {memo.company_name}. No discrepancies or cross-section issues "
            f"were identified in the analysis, suggesting strong internal consistency across source materials."
        )
    else:
        _verb = 'was' if _pre_total == 1 else 'were'
        _theme_sentence = ('; '.join(_theme_parts).capitalize() + '.') if _theme_parts else ''
        _framing_text = (
            f"This report evaluates {memo.company_name}. Across the full analysis, "
            f"{_count_str} {_verb} identified. {_theme_sentence}".strip()
        )

    framing_para = doc.add_paragraph()
    framing_para.add_run(_framing_text)
    framing_para.paragraph_format.space_after = Pt(8)

    doc.add_paragraph()  # Spacer

    total_discrepancies = 0
    sections_with_discrepancies = []

    # Section 1: Section-Level Discrepancies
    doc.add_heading('I. Section-Level Discrepancies', level=1)

    any_section_discrepancies = False
    for section_name, section_obj in section_map:  # section_map defined above during pre-computation
        discrepancies = getattr(section_obj, 'discrepancies', None) or []
        if discrepancies:
            any_section_discrepancies = True
            sections_with_discrepancies.append(section_name)
            total_discrepancies += len(discrepancies)

            heading = doc.add_heading(section_name, level=2)
            for run in heading.runs:
                run.font.color.rgb = DISCREPANCY_RED

            for d in discrepancies:
                p = doc.add_paragraph(style='List Bullet')
                p.add_run(str(d))

    if not any_section_discrepancies:
        p = doc.add_paragraph()
        run = p.add_run('No section-level discrepancies were identified between source materials.')
        run.italic = True

    # Section 2: Cross-Section Issues
    doc.add_page_break()
    doc.add_heading('II. Cross-Section Issues', level=1)

    if memo.cross_section_issues:
        p = doc.add_paragraph()
        run = p.add_run('Identified by synthesis agent after comparing all specialist sections side-by-side.')
        run.italic = True

        for issue in memo.cross_section_issues:
            issue_type = issue.issue_type if hasattr(issue, 'issue_type') else 'unknown'
            type_label = {"contradiction": "CONTRADICTION", "gap": "GAP", "tension": "TENSION"}.get(issue_type, str(issue_type).upper())
            sections_list = issue.sections_involved if hasattr(issue, 'sections_involved') else []
            sections_str = " / ".join(str(s) for s in sections_list)

            p = doc.add_paragraph(style='List Bullet')
            p.add_run(f'[{type_label}] ').bold = True
            p.add_run(f'({sections_str}): {issue.description}')

            if hasattr(issue, 'recommendation') and issue.recommendation:
                rec_p = doc.add_paragraph()
                rec_p.paragraph_format.left_indent = Inches(0.5)
                run = rec_p.add_run(f'Recommendation: {issue.recommendation}')
                run.italic = True

        total_discrepancies += len(memo.cross_section_issues)
    else:
        p = doc.add_paragraph()
        run = p.add_run('No cross-section issues were identified.')
        run.italic = True

    # Section 3: Enrichment Discrepancies
    doc.add_page_break()
    doc.add_heading('III. Enrichment Discrepancies', level=1)

    enrichment_discrepancy_count = 0
    if memo.enrichment_data:
        # Founder verification discrepancies
        founder_verifications = memo.enrichment_data.get('founder_verifications', [])
        founder_discreps = []
        for fv in founder_verifications:
            discreps = fv.get('discrepancies_with_memo', [])
            if discreps:
                founder_discreps.append((fv.get('founder_name', 'Unknown'), discreps))

        if founder_discreps:
            doc.add_heading('Founder Verification Mismatches', level=2)
            for founder_name, discreps in founder_discreps:
                p = doc.add_paragraph()
                p.add_run(f'{founder_name}: ').bold = True
                for d in discreps:
                    doc.add_paragraph(str(d), style='List Bullet')
                    enrichment_discrepancy_count += 1

        # Market validation contradictions
        market_validations = memo.enrichment_data.get('market_validations', [])
        contradictions = [mv for mv in market_validations if mv.get('supports_memo') is False]

        if contradictions:
            doc.add_heading('Market Claim Contradictions', level=2)
            for mv in contradictions:
                p = doc.add_paragraph(style='List Bullet')
                topic = mv.get('topic', 'Unknown')
                finding = mv.get('finding', '')
                memo_claim = mv.get('memo_claim', '')
                source_label = mv.get('source', 'web search')
                p.add_run(f'[{source_label}] {topic}: ').bold = True
                p.add_run(finding)
                if memo_claim:
                    sub_p = doc.add_paragraph()
                    sub_p.paragraph_format.left_indent = Inches(0.5)
                    run = sub_p.add_run(f'Memo claimed: {memo_claim}')
                    run.italic = True
                enrichment_discrepancy_count += 1

        if not founder_discreps and not contradictions:
            p = doc.add_paragraph()
            run = p.add_run('No enrichment-sourced discrepancies found.')
            run.italic = True
    else:
        p = doc.add_paragraph()
        run = p.add_run('No enrichment data available for this memo.')
        run.italic = True

    total_discrepancies += enrichment_discrepancy_count

    # Section 4: Summary
    doc.add_heading('IV. Summary', level=1)

    summary_table = doc.add_table(rows=4, cols=2)
    summary_table.style = 'Table Grid'

    rows_data = [
        ('Total discrepancies', str(total_discrepancies)),
        ('Sections with discrepancies', ', '.join(sections_with_discrepancies) if sections_with_discrepancies else 'None'),
        ('Cross-section issues', str(len(memo.cross_section_issues))),
        ('Enrichment discrepancies', str(enrichment_discrepancy_count)),
    ]
    for i, (label, value) in enumerate(rows_data):
        summary_table.rows[i].cells[0].text = label
        summary_table.rows[i].cells[0].paragraphs[0].runs[0].bold = True
        summary_table.rows[i].cells[1].text = value

    doc.save(output_path)
    return output_path


def format_enrichment_report_docx(memo: InvestmentMemo, output_path: str) -> str:
    """
    Generate a standalone enrichment/real-time data DOCX from the memo.

    Formats enrichment_data dict into a professional report showing
    all external data gathered during the enrichment step.

    Args:
        memo: The InvestmentMemo with enrichment_data populated
        output_path: Path to save the .docx file

    Returns:
        Path to the saved file
    """
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    doc = Document()

    OLIVE_GREEN = RGBColor(0x4F, 0x6D, 0x28)
    EXTERNAL_PURPLE = RGBColor(0x7B, 0x2D, 0x8B)

    # Page margins
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)

    # Styles
    style = doc.styles['Normal']
    style.font.name = 'Avenir Next LT Pro'
    style.font.size = Pt(11)

    for i in range(4):
        hs = doc.styles[f'Heading {i}'] if i > 0 else doc.styles['Title']
        hs.font.name = 'Avenir Next LT Pro Demi'
        hs.font.color.rgb = OLIVE_GREEN
        hs.element.rPr.rFonts.set(qn('w:ascii'), 'Avenir Next LT Pro Demi')
        hs.element.rPr.rFonts.set(qn('w:hAnsi'), 'Avenir Next LT Pro Demi')

    def _add_hyperlink(paragraph, text, url):
        """Add a purple hyperlink to a paragraph."""
        r_id = doc.part.relate_to(
            url,
            'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',
            is_external=True
        )
        hyperlink = OxmlElement('w:hyperlink')
        hyperlink.set(qn('r:id'), r_id)
        new_run = OxmlElement('w:r')
        rPr = OxmlElement('w:rPr')
        c = OxmlElement('w:color')
        c.set(qn('w:val'), '7B2D8B')
        rPr.append(c)
        u = OxmlElement('w:u')
        u.set(qn('w:val'), 'single')
        rPr.append(u)
        new_run.append(rPr)
        run_text = OxmlElement('w:t')
        run_text.text = text
        new_run.append(run_text)
        hyperlink.append(new_run)
        paragraph._element.append(hyperlink)

    def _labeled(label, value, bold_label=True):
        p = doc.add_paragraph()
        p.add_run(f'{label}: ').bold = bold_label
        p.add_run(str(value) if value else 'N/A')
        return p

    # Title
    title = doc.add_heading(f'External Data Report: {memo.company_name}', level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in title.runs:
        run.font.name = 'Avenir Next LT Pro Demi'
        run.font.color.rgb = OLIVE_GREEN

    # Check if enrichment data exists
    if not memo.enrichment_data:
        doc.add_paragraph()
        p = doc.add_paragraph()
        run = p.add_run('No enrichment data available. Enrichment was either disabled or failed during extraction.')
        run.italic = True
        doc.add_paragraph()
        p = doc.add_paragraph()
        p.add_run('Troubleshooting: ').bold = True
        p.add_run('Ensure GEMINI_API_KEY is set in your environment variables. '
                   'The enrichment system requires at least one provider to be available.')
        doc.save(output_path)
        return output_path

    data = memo.enrichment_data

    # Check if enrichment ran but failed
    if data.get('enrichment_failed'):
        doc.add_paragraph()
        p = doc.add_paragraph()
        run = p.add_run('Enrichment encountered an error during execution.')
        run.italic = True
        run.font.color.rgb = RGBColor(0xCC, 0x00, 0x00)
        doc.add_paragraph()
        p = doc.add_paragraph()
        p.add_run('Error: ').bold = True
        p.add_run(f"{data.get('error_type', 'Unknown')}: {data.get('error', 'No details available')}")
        doc.save(output_path)
        return output_path

    providers_used = data.get('providers_used', [])
    providers_failed = data.get('providers_failed', [])
    total_calls = data.get('total_api_calls', 0)
    total_time = data.get('total_enrichment_time_seconds', 0)
    founder_verifications = data.get('founder_verifications', [])
    linkedin_profiles = data.get('linkedin_profiles', [])
    competitor_funding = data.get('competitor_funding', [])
    company_activity = data.get('company_activity')
    market_validations = data.get('market_validations', [])

    # ── HEADER SUMMARY BOX ──
    summary_table = doc.add_table(rows=3, cols=2)
    summary_table.style = 'Table Grid'
    summary_data = [
        ('Company', memo.company_name),
        ('Date', str(memo.date_prepared)),
        ('Prepared by', str(memo.prepared_by)),
    ]
    for i, (label, value) in enumerate(summary_data):
        summary_table.rows[i].cells[0].text = label
        summary_table.rows[i].cells[0].paragraphs[0].runs[0].bold = True
        summary_table.rows[i].cells[0].width = Inches(1.5)
        summary_table.rows[i].cells[1].text = str(value) if value else '—'
        summary_table.rows[i].cells[1].width = Inches(5)
    # Second row of metadata
    meta_row = summary_table.add_row().cells
    meta_row[0].text = 'Providers'
    meta_row[0].paragraphs[0].runs[0].bold = True
    meta_row[1].text = ', '.join(providers_used) if providers_used else '—'
    meta_row = summary_table.add_row().cells
    meta_row[0].text = 'API Calls / Time'
    meta_row[0].paragraphs[0].runs[0].bold = True
    time_str = f'{total_time:.1f}s' if isinstance(total_time, (int, float)) else str(total_time)
    meta_row[1].text = f'{total_calls} calls, {time_str}'

    doc.add_paragraph()  # Spacer

    # ── FLAGS FOR FOLLOW-UP ──
    # Collect the most investment-relevant discrepancies across all data
    all_flags = []
    FLAG_EMOJI = '\U0001f6a9'  # 🚩
    for fv in founder_verifications:
        for d in fv.get('discrepancies_with_memo', []):
            d_clean = str(d).replace('[LinkedIn] ', '')
            all_flags.append(f"{fv.get('founder_name', 'Founder')}: {d_clean}")
    for mv in market_validations:
        if mv.get('supports_memo') is False:
            all_flags.append(f"{mv.get('topic', 'Market')}: {mv.get('finding', '')}")
    # LinkedIn contradictions
    li_signals = [mv for mv in market_validations if mv.get('source') == 'linkedin']
    for sig in li_signals:
        if sig.get('supports_memo') is False and sig.get('finding'):
            flag_text = f"Company signal: {sig.get('finding', '')}"
            if flag_text not in all_flags:
                all_flags.append(flag_text)

    if all_flags:
        heading = doc.add_heading('Flags for Follow-Up', level=1)
        for run in heading.runs:
            run.font.color.rgb = RGBColor(0xCC, 0x00, 0x00)
        for flag in all_flags[:5]:
            bp = doc.add_paragraph(style='List Bullet')
            bp.add_run(f'{FLAG_EMOJI} ').bold = True
            bp.add_run(str(flag))
        doc.add_paragraph()

    # Track all discrepancy text to prevent duplicates across sections
    _seen_discrepancies = set()

    def _is_duplicate_discrepancy(text):
        normalized = str(text).lower().strip().replace('[linkedin] ', '')
        # Check for near-match with any seen discrepancy
        for seen in _seen_discrepancies:
            # Simple word overlap check
            words_new = set(normalized.split())
            words_seen = set(seen.split())
            if words_new and words_seen:
                overlap = len(words_new & words_seen) / max(len(words_new | words_seen), 1)
                if overlap > 0.5:
                    return True
        _seen_discrepancies.add(normalized)
        return False

    # Build LinkedIn profile lookup by founder name for merging
    li_profile_map = {}
    for lp in linkedin_profiles:
        li_profile_map[lp.get('founder_name', '')] = lp

    # ══════════════════════════════════════════════════════════════
    # SECTION 1: FOUNDER PROFILES (merged)
    # ══════════════════════════════════════════════════════════════
    section_num = 0
    if founder_verifications:
        section_num += 1
        doc.add_heading(f'{section_num}. Founder Profiles', level=1)

        for fv in founder_verifications:
            fname = fv.get('founder_name', 'Unknown Founder')
            doc.add_heading(fname, level=2)
            lp = li_profile_map.get(fname, {})

            # ── Profile Summary ──
            summary_text = fv.get('verification_summary', '')
            if summary_text:
                # Remove [LinkedIn] prefix artifacts
                summary_text = summary_text.replace('[LinkedIn] ', '').strip()
                p = doc.add_paragraph()
                p.add_run('Profile Summary: ').bold = True
                p.add_run(summary_text)

            # ── Claimed vs. Verified table ──
            discrepancies = fv.get('discrepancies_with_memo', [])
            # Also pull LinkedIn-tagged discrepancies
            if discrepancies:
                doc.add_heading('Claimed vs. Verified', level=3)
                cv_table = doc.add_table(rows=1, cols=3)
                cv_table.style = 'Table Grid'
                cv_hdr = cv_table.rows[0].cells
                for cell, text in zip(cv_hdr, ['Memo Claim', 'External Finding', 'Severity']):
                    cell.text = text
                    cell.paragraphs[0].runs[0].bold = True
                cv_hdr[0].width = Inches(2.5)
                cv_hdr[1].width = Inches(3)
                cv_hdr[2].width = Inches(1)

                for d in discrepancies:
                    if _is_duplicate_discrepancy(d):
                        continue
                    d_str = str(d).replace('[LinkedIn] ', '')
                    # Parse discrepancy into claim vs finding if possible
                    # Common patterns: "Memo says X but LinkedIn shows Y"
                    memo_part = d_str
                    finding_part = d_str
                    for splitter in [' but ', ' however ', ' vs ', ' versus ', ' while ']:
                        if splitter in d_str.lower():
                            idx = d_str.lower().index(splitter)
                            memo_part = d_str[:idx].strip()
                            finding_part = d_str[idx + len(splitter):].strip()
                            break

                    # Determine severity
                    d_lower = d_str.lower()
                    if any(kw in d_lower for kw in ['dual employment', 'unverifiable', 'not found',
                                                     'no record', 'contradicts', 'false', 'fabricat']):
                        severity = f'{FLAG_EMOJI} Flag'
                    elif any(kw in d_lower for kw in ['different', 'discrepancy', 'mismatch', 'missing']):
                        severity = 'Notable'
                    else:
                        severity = 'Minor'

                    row = cv_table.add_row().cells
                    row[0].text = memo_part
                    row[1].text = finding_part
                    row[2].text = severity
                    row[0].width = Inches(2.5)
                    row[1].width = Inches(3)
                    row[2].width = Inches(1)

            # ── New Information (not in memo) ──
            new_info_items = []
            for a in fv.get('notable_achievements', []):
                a_clean = str(a).replace('[LinkedIn] ', '')
                # Filter trivial items
                trivial_keywords = ['lists', 'among skills', 'skill endorsement', 'follows']
                if not any(kw in a_clean.lower() for kw in trivial_keywords):
                    new_info_items.append(a_clean)

            if new_info_items:
                p = doc.add_paragraph()
                p.add_run('New Information (not in memo):').bold = True
                for nf in new_info_items:
                    doc.add_paragraph(str(nf), style='List Bullet')

            # ── LinkedIn Snapshot (condensed) ──
            if lp:
                doc.add_heading('LinkedIn Snapshot', level=3)

                # Current roles (all concurrent)
                current_roles = []
                for exp in lp.get('experiences', []):
                    if exp.get('is_current'):
                        current_roles.append(f"{exp.get('title', '—')} at {exp.get('company', '—')}")
                if not current_roles and (lp.get('current_title') or lp.get('current_company')):
                    current_roles.append(f"{lp.get('current_title', '—')} at {lp.get('current_company', '—')}")
                if current_roles:
                    _labeled('Current Roles', '; '.join(current_roles))

                # Education (degrees only, no high school)
                educations = lp.get('educations', [])
                edu_items = []
                for edu in educations:
                    degree = edu.get('degree', '')
                    # Skip high school / secondary entries
                    if any(kw in (edu.get('school', '') + degree).lower() for kw in ['high school', 'secondary', 'preparatory']):
                        continue
                    parts = [edu.get('school', '')]
                    if degree:
                        parts.append(degree)
                    if edu.get('field_of_study'):
                        parts.append(edu['field_of_study'])
                    edu_items.append(' — '.join(p for p in parts if p))
                if edu_items:
                    _labeled('Education', '; '.join(edu_items))

                # Relevant experience (last 5 roles with tenure)
                experiences = lp.get('experiences', [])
                if experiences:
                    p = doc.add_paragraph()
                    p.add_run('Recent Experience:').bold = True
                    for exp in experiences[:5]:
                        exp_title = exp.get('title', '—')
                        exp_company = exp.get('company', '—')
                        exp_duration = exp.get('duration', '')
                        current = ' (current)' if exp.get('is_current') else ''
                        duration_str = f' — {exp_duration}' if exp_duration else ''
                        doc.add_paragraph(
                            f"{exp_title} at {exp_company}{duration_str}{current}",
                            style='List Bullet'
                        )

                # Top skills (5 max, relevant only)
                skills = lp.get('skills', [])
                if skills:
                    _labeled('Top Skills', ', '.join(skills[:5]))

            # ── Recent LinkedIn Activity (max 2 posts, investment-relevant) ──
            posts = lp.get('recent_posts', []) if lp else []
            if posts:
                # Sort by engagement, pick top 2
                sorted_posts = sorted(posts, key=lambda x: (x.get('num_likes', 0) or 0), reverse=True)
                p = doc.add_paragraph()
                p.add_run('Recent LinkedIn Activity:').bold = True
                for post in sorted_posts[:2]:
                    text = post.get('text', '')
                    # Summarize to one line (first sentence or first 120 chars)
                    first_sentence = text.split('.')[0].strip() if '.' in text[:150] else text[:120].strip()
                    likes = post.get('num_likes', 0) or 0
                    comments = post.get('num_comments', 0) or 0
                    doc.add_paragraph(
                        f"{first_sentence}. ({likes} likes, {comments} comments)",
                        style='List Bullet'
                    )

            # ── Confidence ──
            confidence = str(fv.get('confidence', 'MEDIUM')).capitalize()
            # Build a rationale
            has_linkedin = bool(lp)
            has_discrepancies = bool(discrepancies)
            rationale_parts = []
            if has_linkedin:
                rationale_parts.append('LinkedIn profile found and cross-referenced')
            else:
                rationale_parts.append('No LinkedIn profile available for verification')
            if has_discrepancies:
                rationale_parts.append(f'{len(discrepancies)} discrepancies identified')
            else:
                rationale_parts.append('core facts consistent across sources')

            p = doc.add_paragraph()
            run = p.add_run(f'Confidence: {confidence}')
            run.font.color.rgb = EXTERNAL_PURPLE
            run.font.size = Pt(9)
            p.add_run(f' — {"; ".join(rationale_parts)}.').font.size = Pt(9)
            if fv.get('raw_source_url'):
                p.add_run('  |  ')
                _add_hyperlink(p, 'Source', fv['raw_source_url'])
            if lp and lp.get('linkedin_url'):
                p.add_run('  |  ')
                _add_hyperlink(p, 'LinkedIn', lp['linkedin_url'])

    # ══════════════════════════════════════════════════════════════
    # SECTION 2: COMPANY SIGNAL
    # ══════════════════════════════════════════════════════════════
    if company_activity and company_activity.get('recent_posts'):
        section_num += 1
        doc.add_heading(f'{section_num}. Company Signal', level=1)

        # Activity assessment
        if company_activity.get('notes'):
            doc.add_paragraph(company_activity['notes'])

        # Investment signals with consistent tagging
        li_signals = [mv for mv in market_validations if mv.get('source') == 'linkedin']
        if li_signals:
            p = doc.add_paragraph()
            p.add_run('Investment-Relevant Signals:').bold = True

            for sig in li_signals:
                if sig.get('supports_memo') is True:
                    tag = 'SUPPORTS'
                    tag_color = OLIVE_GREEN
                elif sig.get('supports_memo') is False:
                    tag = 'CONTRADICTS'
                    tag_color = RGBColor(0xCC, 0x00, 0x00)
                else:
                    tag = 'NEUTRAL'
                    tag_color = RGBColor(0x66, 0x66, 0x66)

                bp = doc.add_paragraph(style='List Bullet')
                vrun = bp.add_run(f'[{tag}] ')
                vrun.bold = True
                vrun.font.color.rgb = tag_color
                finding = f'{sig.get("topic", "")}: {sig.get("finding", "")}'
                if sig.get('memo_claim'):
                    finding += f' (Memo claims: "{sig["memo_claim"]}")'
                bp.add_run(finding)

        # Recent posts (summarized, top 3 by engagement)
        posts = company_activity['recent_posts']
        sorted_posts = sorted(posts, key=lambda x: (x.get('num_likes', 0) or 0), reverse=True)
        relevant_posts = sorted_posts[:3]
        if relevant_posts:
            p = doc.add_paragraph()
            p.add_run(f'Notable Posts ({len(posts)} total):').bold = True
            for post in relevant_posts:
                text = post.get('text', '')
                first_sentence = text.split('.')[0].strip() if '.' in text[:150] else text[:120].strip()
                likes = post.get('num_likes', 0) or 0
                comments = post.get('num_comments', 0) or 0
                date_str = f" ({post['posted_date']})" if post.get('posted_date') else ""
                doc.add_paragraph(
                    f"{first_sentence}.{date_str} — {likes} likes, {comments} comments",
                    style='List Bullet'
                )

        # Source link
        if company_activity.get('company_linkedin_url'):
            p = doc.add_paragraph()
            run = p.add_run('Source: ')
            run.font.size = Pt(9)
            run.font.color.rgb = EXTERNAL_PURPLE
            _add_hyperlink(p, 'Company LinkedIn Page', company_activity['company_linkedin_url'])

    # ══════════════════════════════════════════════════════════════
    # SECTION 3: COMPETITOR INTELLIGENCE
    # ══════════════════════════════════════════════════════════════
    if competitor_funding:
        section_num += 1
        doc.add_heading(f'{section_num}. Competitor Intelligence', level=1)

        # Comparison table
        comp_table = doc.add_table(rows=1, cols=8)
        comp_table.style = 'Table Grid'
        comp_headers = ['Company', 'Stage/Type', 'Total Funding', 'Last Round', 'Valuation', 'Employees', 'HQ', 'Key Investors']
        hdr_cells = comp_table.rows[0].cells
        for cell, text in zip(hdr_cells, comp_headers):
            cell.text = text
            cell.paragraphs[0].runs[0].bold = True

        for cf in competitor_funding:
            row = comp_table.add_row().cells
            row[0].text = cf.get('competitor_name', '—')
            # Stage/Type from last round type
            row[1].text = cf.get('last_round_type', '—') or '—'
            row[2].text = cf.get('total_funding', '—') or '—'
            # Last round: amount + date
            last_round = cf.get('last_round_amount', '—') or '—'
            if cf.get('last_round_date'):
                last_round += f' ({cf["last_round_date"]})'
            row[3].text = last_round
            row[4].text = cf.get('valuation', '—') or '—'
            row[5].text = str(cf.get('employee_count', '—')) if cf.get('employee_count') else '—'
            row[6].text = cf.get('headquarters', '—') or '—'
            investors = cf.get('key_investors', [])
            row[7].text = ', '.join(investors) if investors else '—'

        doc.add_paragraph()  # Spacer

        # Narrative context
        competitor_names = [cf.get('competitor_name', '') for cf in competitor_funding if cf.get('competitor_name')]
        well_funded = [cf for cf in competitor_funding if cf.get('total_funding')]
        context_parts = []
        if competitor_names:
            context_parts.append(f"The competitive landscape includes {len(competitor_names)} identified players: {', '.join(competitor_names)}.")
        if well_funded:
            max_funded = max(well_funded, key=lambda x: len(str(x.get('total_funding', ''))))
            context_parts.append(f"The most well-funded competitor is {max_funded.get('competitor_name', '—')} with {max_funded.get('total_funding', 'undisclosed')} raised.")
        if context_parts:
            doc.add_paragraph(' '.join(context_parts))

        # Footnote
        p = doc.add_paragraph()
        run = p.add_run(f'Competitor data sourced from {", ".join(providers_used) if providers_used else "external APIs"}; '
                        f'all valuations and funding figures are as of report date and should be independently verified.')
        run.italic = True
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    # ══════════════════════════════════════════════════════════════
    # SECTION 4: PATENT LANDSCAPE (kept as-is, renumbered)
    # ══════════════════════════════════════════════════════════════
    patent_landscape = data.get('patent_landscape')
    if patent_landscape:
        section_num += 1
        doc.add_heading(f'{section_num}. Patent Landscape', level=1)
        _labeled('Search Query', patent_landscape.get('search_query', 'N/A'))
        _labeled('Total Patents Found', str(patent_landscape.get('total_patents_found', 0)))

        company_patents = patent_landscape.get('company_patents', [])
        if company_patents:
            doc.add_heading('Company Patents', level=2)
            table = doc.add_table(rows=1, cols=4)
            table.style = 'Table Grid'
            hdr = table.rows[0].cells
            for cell, text in zip(hdr, ['Number', 'Title', 'Status', 'Filing Date']):
                cell.text = text
                cell.paragraphs[0].runs[0].bold = True
            for pat in company_patents:
                row = table.add_row().cells
                row[0].text = pat.get('patent_number', 'N/A') or 'N/A'
                row[1].text = pat.get('title', 'N/A')
                row[2].text = pat.get('status', 'unknown')
                row[3].text = pat.get('filing_date', 'N/A') or 'N/A'

        competitor_patents = patent_landscape.get('competitor_patents', [])
        if competitor_patents:
            doc.add_heading('Competitor Patents', level=2)
            table = doc.add_table(rows=1, cols=4)
            table.style = 'Table Grid'
            hdr = table.rows[0].cells
            for cell, text in zip(hdr, ['Number', 'Title', 'Assignee', 'Filing Date']):
                cell.text = text
                cell.paragraphs[0].runs[0].bold = True
            for pat in competitor_patents:
                row = table.add_row().cells
                row[0].text = pat.get('patent_number', 'N/A') or 'N/A'
                row[1].text = pat.get('title', 'N/A')
                row[2].text = pat.get('assignee', 'N/A') or 'N/A'
                row[3].text = pat.get('filing_date', 'N/A') or 'N/A'

        if patent_landscape.get('landscape_summary'):
            _labeled('Summary', patent_landscape['landscape_summary'])

    # ══════════════════════════════════════════════════════════════
    # SECTION 5: SEC FILING VALIDATION (renumbered)
    # ══════════════════════════════════════════════════════════════
    sec_filings = data.get('sec_filings', [])
    if sec_filings:
        section_num += 1
        doc.add_heading(f'{section_num}. SEC Filing Validation', level=1)
        table = doc.add_table(rows=1, cols=5)
        table.style = 'Table Grid'
        hdr = table.rows[0].cells
        for cell, text in zip(hdr, ['Company', 'CIK', 'Ticker', 'Filing Type', 'Filing Date']):
            cell.text = text
            cell.paragraphs[0].runs[0].bold = True
        for sf in sec_filings:
            row = table.add_row().cells
            row[0].text = sf.get('company_name', 'N/A')
            row[1].text = sf.get('cik', 'N/A') or 'N/A'
            row[2].text = sf.get('ticker', 'N/A') or 'N/A'
            row[3].text = sf.get('filing_type', 'N/A') or 'N/A'
            row[4].text = sf.get('filing_date', 'N/A') or 'N/A'

    # ══════════════════════════════════════════════════════════════
    # SECTION 6: MARKET VALIDATIONS (renumbered)
    # ══════════════════════════════════════════════════════════════
    non_linkedin_validations = [mv for mv in market_validations if mv.get('source') != 'linkedin']
    if non_linkedin_validations:
        section_num += 1
        doc.add_heading(f'{section_num}. Market Validations', level=1)
        for mv in non_linkedin_validations:
            if mv.get('supports_memo') is True:
                tag = 'SUPPORTS'
                tag_color = OLIVE_GREEN
            elif mv.get('supports_memo') is False:
                tag = 'CONTRADICTS'
                tag_color = RGBColor(0xCC, 0x00, 0x00)
            else:
                tag = 'NEUTRAL'
                tag_color = RGBColor(0x66, 0x66, 0x66)

            bp = doc.add_paragraph(style='List Bullet')
            vrun = bp.add_run(f'[{tag}] ')
            vrun.bold = True
            vrun.font.color.rgb = tag_color
            finding_text = f'{mv.get("topic", "Unknown")}: {mv.get("finding", "N/A")}'
            if mv.get('memo_claim'):
                finding_text += f' (Memo claims: "{mv["memo_claim"]}")'
            bp.add_run(finding_text)

            if mv.get('raw_source_url'):
                src_p = doc.add_paragraph()
                src_p.paragraph_format.left_indent = Inches(0.25)
                _add_hyperlink(src_p, 'Source', mv['raw_source_url'])

    # ══════════════════════════════════════════════════════════════
    # SECTION 7: COMPANY NEWS (renumbered)
    # ══════════════════════════════════════════════════════════════
    company_news = data.get('company_news', [])
    if company_news:
        section_num += 1
        doc.add_heading(f'{section_num}. Company News', level=1)
        for news in company_news:
            p = doc.add_paragraph()
            p.add_run(news.get('headline', 'No headline')).bold = True
            if news.get('date'):
                p.add_run(f'  ({news["date"]})')
            doc.add_paragraph(news.get('summary', 'N/A'))
            if news.get('relevance'):
                p2 = doc.add_paragraph()
                p2.paragraph_format.left_indent = Inches(0.25)
                run = p2.add_run(f'Relevance: {news["relevance"]}')
                run.italic = True
            if news.get('url'):
                p3 = doc.add_paragraph()
                p3.paragraph_format.left_indent = Inches(0.25)
                _add_hyperlink(p3, 'Source', news['url'])

    # ── METADATA FOOTER (compact, not a top-level section) ──
    doc.add_paragraph()  # Spacer
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    meta_parts = [
        f'API Calls: {total_calls}',
        f'Enrichment Time: {time_str}',
        f'Providers: {", ".join(providers_used) if providers_used else "None"}',
    ]
    if providers_failed:
        meta_parts.append(f'Failed: {", ".join(providers_failed)}')
    run = p.add_run(' | '.join(meta_parts))
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor(0x99, 0x99, 0x99)

    doc.save(output_path)
    return output_path


# =============================================================================
# CLI
# =============================================================================

def convert_json_to_docx(json_path: str, output_path: str = None) -> str:
    """
    Convert an existing JSON memo file to Word document.

    Args:
        json_path: Path to the JSON memo file
        output_path: Optional output path (defaults to same name with .docx)

    Returns:
        Path to the saved Word document
    """
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    memo = InvestmentMemo(**data)

    if output_path is None:
        output_path = json_path.replace('.json', '.docx')

    return format_memo_docx(memo, output_path)


if __name__ == "__main__":
    import sys

    # Check for convert mode
    if len(sys.argv) >= 2 and sys.argv[1] == "--convert":
        if len(sys.argv) < 3:
            print("Usage: python extract_memo.py --convert <json_path> [output_path]")
            print()
            print("Example:")
            print("  python extract_memo.py --convert rhoic_memo.json")
            print("  python extract_memo.py --convert rhoic_memo.json output.docx")
            sys.exit(1)

        json_path = sys.argv[2]
        if len(sys.argv) > 3:
            output_path = sys.argv[3]
        else:
            output_dir = Path(__file__).parent / "TEST MEMOS"
            output_dir.mkdir(exist_ok=True)
            output_path = str(output_dir / Path(json_path).with_suffix(".docx").name)

        print(f"Converting {json_path} to Word document...")
        result_path = convert_json_to_docx(json_path, output_path)
        print(f"Word document saved to: {result_path}")

        sys.exit(0)

    if len(sys.argv) < 3:
        print("Usage: python extract_memo.py <dataroom_path> <company_name>")
        print("       python extract_memo.py --convert <json_path> [output_path]")
        print()
        print("Examples:")
        print("  python extract_memo.py data/test_company Rhoic")
        print("  python extract_memo.py --convert rhoic_memo.json")
        sys.exit(1)

    dataroom_path = sys.argv[1]
    company_name = sys.argv[2]

    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("ERROR: OPENAI_API_KEY not set")
        print("Set it with: export OPENAI_API_KEY='your-key'")
        sys.exit(1)

    # Extract memo
    memo = extract_full_memo(dataroom_path, company_name)

    # Output directory
    output_dir = Path(__file__).parent / "TEST MEMOS"
    output_dir.mkdir(exist_ok=True)

    # Save as JSON
    json_path = output_dir / f"{company_name.lower()}_memo.json"
    with open(json_path, "w", encoding="utf-8") as f:
        f.write(memo.model_dump_json(indent=2))
    print(f"\nJSON saved to: {json_path}")

    # Save as Markdown
    md_path = output_dir / f"{company_name.lower()}_memo.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(format_memo_markdown(memo))
    print(f"Markdown saved to: {md_path}")

    # Save as Word document
    docx_path = output_dir / f"{company_name.lower()}_memo.docx"
    format_memo_docx(memo, str(docx_path))
    print(f"Word document saved to: {docx_path}")

    # === Companion Files ===
    name = company_name.lower().replace(" ", "_")

    # Short Form Memo
    try:
        client = OpenAI()
        short_form = generate_short_form_memo(client, memo)
        short_path = output_dir / f"{name}_short_memo.docx"
        format_short_form_docx(short_form, company_name, str(short_path))
        print(f"Short form memo saved to: {short_path}")
    except Exception as e:
        print(f"Short form generation failed: {e}")

    # Discrepancy Tracker
    try:
        disc_path = output_dir / f"{name}_discrepancies.docx"
        format_discrepancy_tracker_docx(memo, str(disc_path))
        print(f"Discrepancy tracker saved to: {disc_path}")
    except Exception as e:
        print(f"Discrepancy tracker failed: {e}")

    # Enrichment Report
    try:
        enrich_path = output_dir / f"{name}_enrichment.docx"
        format_enrichment_report_docx(memo, str(enrich_path))
        print(f"Enrichment report saved to: {enrich_path}")
    except Exception as e:
        print(f"Enrichment report failed: {e}")
