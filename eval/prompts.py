"""Judge prompt templates and scoring rubrics for the evaluation framework."""


# ── Rubric text for each axis ──────────────────────────────────────────────

RUBRICS = {
    "factual_accuracy": """FACTUAL ACCURACY (1-5):
5 - Every claim is directly traceable to a source document. Citations are precise
    (correct file, page, quote). No hallucinated facts, figures, or claims.
4 - All major claims are sourced. 1-2 minor details may lack citations or have
    slightly imprecise quotes, but no fabricated information.
3 - Most claims are sourced, but some non-trivial claims lack citations or have
    inaccurate source attribution. No outright hallucinations of major facts.
2 - Multiple unsourced claims. Some claims cannot be verified against the source
    documents, suggesting possible hallucination. Citation accuracy is inconsistent.
1 - Significant hallucinated claims. Facts or figures appear that exist in no
    source document. Citations are frequently wrong or fabricated.""",

    "completeness": """COMPLETENESS (1-5):
5 - All important information from the source documents is extracted. No significant
    facts, figures, or qualitative insights left on the table. Fields are populated
    when data exists.
4 - Nearly all important information captured. 1-2 minor data points missed, but
    all major facts and figures are present.
3 - Core information captured, but several secondary data points are missing.
    Some fields are null when source documents contain relevant data.
2 - Significant information gaps. Multiple important facts from source documents
    are absent. Several fields that should be populated are null or shallow.
1 - Most available information is missing. The section is skeletal relative to
    what the source documents contain.""",

    "source_hierarchy": """SOURCE HIERARCHY COMPLIANCE (1-5):
5 - Diligence research findings consistently override company claims when they
    conflict. Discrepancies are explicitly flagged with both sources named.
    Source categories are correctly assigned in citations.
4 - Source hierarchy is mostly respected. 1 minor instance where company claims
    are used without noting a diligence research counter-finding. Discrepancies
    are generally flagged.
3 - Source hierarchy is partially followed. Some conflicts are noted, but others
    are missed. Occasional reliance on company claims when diligence research
    provides different data.
2 - Source hierarchy is inconsistently applied. Multiple conflicts are not flagged.
    Company-provided figures are used as primary when diligence research contradicts
    them.
1 - Source hierarchy is ignored. Company claims are treated as ground truth.
    Diligence research findings are underweighted or absent. No discrepancies
    flagged despite conflicts existing.""",

    "analytical_depth": """ANALYTICAL DEPTH (1-5):
5 - Goes beyond surface extraction to provide genuine analytical insight. Connects
    dots across sources. Identifies implications not explicitly stated. Provides
    independent risk assessment and critical perspective.
4 - Good analytical framing with some cross-source synthesis. Most analysis adds
    value beyond simple extraction, with a few areas that could be deeper.
3 - Mix of extraction and analysis. Some fields show analytical thinking, others
    are purely restated from source documents without interpretation.
2 - Mostly extraction with minimal analysis. Information is reorganized from
    sources but rarely synthesized or critically evaluated.
1 - Pure extraction / copy-paste. No analytical value added. Reads like a
    document index, not an analyst's assessment.""",
}


# ── Pass 1: Information Inventory ──────────────────────────────────────────

INVENTORY_SYSTEM_PROMPT = """You are an expert VC analyst performing document review.
Your task is to catalog ALL key facts, figures, claims, and data points found in
a company's data room documents. This catalog will be used as ground truth to
evaluate whether an AI-generated investment memo captured all available information.

Be exhaustive. Every concrete fact matters: numbers, names, dates, claims,
market figures, technical specifications, competitive comparisons, risks mentioned,
milestones, partnerships, funding amounts, patent numbers, etc.

For each fact, note:
1. The exact fact or data point
2. Which source file it comes from
3. The source category (diligence_research, third_party, customer_reference, company_provided, web_research)
4. Which memo section(s) it would be relevant to

Also identify any CONFLICTS between sources -- cases where a diligence research
document says one thing and a company-provided document says something different
about the same topic. These conflicts are critical for evaluating source hierarchy compliance."""


INVENTORY_USER_PROMPT = """Catalog all key facts and data points from these
{company_name} data room documents.

DOCUMENTS:
{documents_text}

MEMO SECTIONS TO MAP FACTS TO:
1. Executive Summary
2. Management Team
3. Market Opportunity
4. Business Model
5. Product & Technology
6. Go-To-Market Strategy
7. Traction & Momentum
8. Competitive Landscape
9. Moat & Defensibility
10. Risks & Open Questions

Return a JSON object with this structure:
{{
  "company_name": "{company_name}",
  "total_documents": <number of unique source files>,
  "total_facts_cataloged": <total number of facts>,
  "facts_by_section": {{
    "Executive Summary": [
      {{
        "fact": "exact fact or data point",
        "source_file": "filename.docx",
        "source_category": "diligence_research",
        "page_or_slide": null,
        "relevant_sections": ["Executive Summary", "Market Opportunity"]
      }}
    ],
    "Management Team": [...],
    ...
  }},
  "source_conflicts": [
    "Diligence says TAM is $X (file A) but company claims TAM is $Y (file B)",
    ...
  ]
}}

Be thorough. Extract EVERY concrete fact, not just the obvious ones. Include
specific dollar amounts, percentages, names, dates, patent numbers, competitor
names, technical specifications, and qualitative assessments from analysts."""


# ── Pass 2: Per-Section Evaluation ─────────────────────────────────────────

SECTION_EVAL_SYSTEM_PROMPT = """You are an expert VC analyst evaluating the quality
of an AI-generated investment memo section. You will be given:

1. The generated memo section (JSON)
2. The source documents that were available for this section
3. An information inventory listing key facts that SHOULD be in this section

Your job is to evaluate on 4 axes, each scored 1-5:

{factual_accuracy_rubric}

{completeness_rubric}

{source_hierarchy_rubric}

{analytical_depth_rubric}

CRITICAL INSTRUCTIONS:
- Be specific. Cite exact field names, quotes, and file names in your evidence.
- Every score must have a justification with concrete examples.
- For factual accuracy: check EVERY citation in the memo against the source docs.
  Does the quoted text actually appear in that file? Is the page number right?
  Is the source_category correctly assigned?
- For completeness: compare the memo against the information inventory.
  What facts from the inventory are missing from the memo?
- For source hierarchy: look for any case where the memo uses a company_provided
  claim when diligence_research says something different. Check that the
  discrepancies field captures all conflicts.
- For analytical depth: distinguish between fields that merely restate source text
  vs. fields that synthesize, compare, or critically evaluate.
- Do NOT give inflated scores. A 3 is average. Reserve 5 for genuinely excellent work.
- Be harsh but fair. The goal is to identify weaknesses so the system can improve."""


SECTION_EVAL_USER_PROMPT = """Evaluate the "{section_name}" section of the
{company_name} investment memo.

=== GENERATED MEMO SECTION ===
{memo_section_json}

=== SOURCE DOCUMENTS FOR THIS SECTION ===
{source_documents_text}

=== INFORMATION INVENTORY (facts that should be in this section) ===
{inventory_for_section}

=== KNOWN SOURCE CONFLICTS ===
{source_conflicts}

Score this section on all 4 axes. Return a JSON object with this structure:
{{
  "section_name": "{section_name}",
  "scores": {{
    "factual_accuracy": {{
      "axis": "factual_accuracy",
      "score": <1-5>,
      "justification": "2-3 sentences explaining the score",
      "evidence": ["specific example 1", "specific example 2"],
      "suggestions": ["actionable improvement 1"]
    }},
    "completeness": {{
      "axis": "completeness",
      "score": <1-5>,
      "justification": "...",
      "evidence": ["..."],
      "suggestions": ["..."]
    }},
    "source_hierarchy": {{
      "axis": "source_hierarchy",
      "score": <1-5>,
      "justification": "...",
      "evidence": ["..."],
      "suggestions": ["..."]
    }},
    "analytical_depth": {{
      "axis": "analytical_depth",
      "score": <1-5>,
      "justification": "...",
      "evidence": ["..."],
      "suggestions": ["..."]
    }}
  }},
  "hallucinated_claims": ["claim not found in any source document"],
  "misattributed_citations": ["citation with wrong source_file, page, or quote"],
  "missing_information": ["key fact from inventory not in the memo"],
  "null_fields_with_data": ["field_name is null but source docs contain relevant data"],
  "unresolved_conflicts": ["conflict between sources not flagged in discrepancies"],
  "hierarchy_violations": ["case where company claim used over diligence finding"],
  "surface_only_fields": ["field_name merely restates source text"],
  "strong_analysis_examples": ["field_name demonstrates good analytical depth"]
}}"""


# ── Pass 3: Cross-Section Synthesis ────────────────────────────────────────

SYNTHESIS_SYSTEM_PROMPT = """You are synthesizing 10 individual section evaluations
of an AI-generated investment memo into an overall assessment.

Look for:
1. Systemic patterns (are the same problems recurring across sections?)
2. The overall quality trajectory (is the memo consistently good/bad, or uneven?)
3. Actionable, specific recommendations for improving the memo generation system

Your recommendations should be concrete enough that an engineer could implement them.
For example:
- "The extraction prompt should explicitly instruct the LLM to compare TAM figures
  across diligence and company sources" (good - specific)
- "Improve accuracy" (bad - too vague)

Prioritize the top 5 improvements by expected impact on memo quality."""


SYNTHESIS_USER_PROMPT = """Here are the per-section evaluations for the {company_name}
investment memo:

{all_section_evaluations_json}

Produce an overall assessment. Return a JSON object with this structure:
{{
  "overall_score": <1.0-5.0>,
  "axis_averages": {{
    "factual_accuracy": <float>,
    "completeness": <float>,
    "source_hierarchy": <float>,
    "analytical_depth": <float>
  }},
  "systemic_strengths": ["strength observed across multiple sections"],
  "systemic_weaknesses": ["weakness observed across multiple sections"],
  "priority_improvements": [
    "Top improvement with specific implementation suggestion",
    "Second improvement...",
    "Third improvement...",
    "Fourth improvement...",
    "Fifth improvement..."
  ],
  "prompt_suggestions": [
    "Specific change to extraction prompts or RAG configuration"
  ]
}}"""
