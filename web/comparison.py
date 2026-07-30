"""
Deal Comparison module for side-by-side analysis of multiple investment memos.

Provides:
- Multi-memo context assembly with dynamic compression
- Streaming comparison chat (model selectable per request, defaults to Haiku)
- Comparison DOCX report generation (mechanical tables + Sonnet observations)
"""

import json
from datetime import date
from pathlib import Path
from typing import Optional, AsyncGenerator

import anthropic

from web.config import OUTPUT_DIR
from web.database import (
    get_comparison,
    get_comparison_history,
    save_comparison_message,
    update_comparison_report_path,
    log_token_usage,
    log_token_usage_sync,
    deduct_credits,
    deduct_credits_sync,
)
from web.auth import calculate_credits
from web.guardrails import check_guardrail

# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------

CHAT_MODEL = "claude-haiku-4-5-20251001"  # default when no model_id is passed
REPORT_MODEL = "claude-sonnet-5"          # DOCX report generation — not user-selectable

# ---------------------------------------------------------------------------
# System prompt — neutral, no recommendations
# ---------------------------------------------------------------------------

COMPARISON_SYSTEM_PROMPT = """\
You are an AI research assistant helping a venture capital investor compare \
multiple companies for potential investment. Investment memos have been \
generated for each company from their respective dataroom documents.

Your role:
- Answer questions by referencing ONLY the provided memo data for each company.
- When citing facts, always specify which company the fact belongs to.
- Present information neutrally. Do NOT rank companies, recommend one over another, \
or use comparative language that implies a value judgment (e.g., "Company A has a \
stronger team" or "Company B's market is more attractive").
- Instead, state objective facts side-by-side and let the investor draw conclusions.
  Example (good): "Company A's TAM is $9B (top-down). Company B's TAM is $4B (bottom-up)."
  Example (bad): "Company A targets a significantly larger market than Company B."
- If data is available for one company but missing for another, note the gap explicitly.
- Be concise and direct. Investors value brevity.
- When facts within a single company's memo conflict between sources, note it \
and indicate the higher-priority source per the trust hierarchy.

IMPORTANT — Investment decision guardrail:
You must NEVER provide investment recommendations or subjective judgments. If the user \
asks whether they should invest, which deal is better, whether a company is a good \
investment, or for your opinion on investment merit, politely decline and explain that \
Woodsy is designed to surface facts and data — not to make investment decisions. Suggest \
they rephrase as a factual question instead.

Do NOT fabricate information. Do NOT reference knowledge outside the provided memos."""

# ---------------------------------------------------------------------------
# Observations prompt for DOCX report (Sonnet)
# ---------------------------------------------------------------------------

OBSERVATIONS_PROMPT = """\
Review the following investment memos for {n} companies and identify:

1. KEY FACTUAL DIFFERENCES: Where the companies diverge on measurable dimensions \
(market size, team composition, technology readiness, revenue stage, business model).
2. DATA GAPS: Where data is available for some companies but missing for others.
3. MARKET OVERLAP: Any shared competitors, customers, or market segments.
4. DISCREPANCY PATTERNS: Which companies had more internal contradictions \
between their source documents.

RULES:
- Do NOT rank or recommend. Do NOT use comparative language implying preference.
- State facts. Example: "Company A claims a $9B TAM using top-down sizing. \
Company B claims a $4B TAM using bottom-up analysis from customer interviews."
- Use headers for each observation category.
- Be concise. Target 400-600 words total."""


# ---------------------------------------------------------------------------
# Memo context loading and compression
# ---------------------------------------------------------------------------

def load_memo_data(job_id: str) -> Optional[dict]:
    """Load and parse a job's memo JSON, returning the parsed dict."""
    output_dir = OUTPUT_DIR / job_id
    if not output_dir.exists():
        return None

    json_files = list(output_dir.glob("*_memo.json"))
    if not json_files:
        return None

    try:
        return json.loads(json_files[0].read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None


def _safe_get(data: dict, *keys, default="N/A"):
    """Safely traverse nested dict keys."""
    current = data
    for key in keys:
        if isinstance(current, dict):
            current = current.get(key)
        else:
            return default
        if current is None:
            return default
    return current


def _extract_full_context(memo: dict) -> str:
    """Extract comprehensive context for a single company (<=3 companies mode)."""
    name = memo.get("company_name", "Unknown")
    lines = [f"Company: {name}"]
    lines.append(f"Sector: {memo.get('sector', 'N/A')} | Stage: {memo.get('stage', 'N/A')} | Location: {memo.get('location', 'N/A')}")

    # Executive Summary
    es = memo.get("executive_summary", {})
    lines.append(f"\nOne-liner: {_safe_get(es, 'one_liner')}")
    lines.append(f"Problem & Urgency: {_safe_get(es, 'problem_and_urgency')}")
    lines.append(f"Unique Insight: {_safe_get(es, 'unique_insight')}")
    lines.append(f"Traction Summary: {_safe_get(es, 'traction_summary')}")
    lines.append(f"Why Now: {_safe_get(es, 'why_now')}")

    # Five M's
    fm = _safe_get(es, "five_ms", default={})
    if isinstance(fm, dict):
        lines.append(f"\n5 M's:")
        lines.append(f"  Management: {fm.get('management_team', 'N/A')}")
        lines.append(f"  Market: {fm.get('market_size', 'N/A')}")
        lines.append(f"  Model: {fm.get('model', 'N/A')}")
        lines.append(f"  Momentum: {fm.get('momentum', 'N/A')}")
        lines.append(f"  Moat: {fm.get('moat', 'N/A')}")

    # Management Team
    mt = memo.get("management_team", {})
    lines.append(f"\nManagement Team Summary: {_safe_get(mt, 'summary')}")
    founders = mt.get("founders", [])
    if founders:
        lines.append("Founders:")
        for f in founders:
            lines.append(f"  - {f.get('name', '?')} ({f.get('title', '?')}): {f.get('background', 'N/A')}")
    lines.append(f"Team Gaps: {', '.join(mt.get('team_gaps', [])) or 'N/A'}")

    # Market Opportunity
    mo = memo.get("market_opportunity", {})
    lines.append(f"\nMarket Summary: {_safe_get(mo, 'summary')}")
    ms = mo.get("market_sizing", {}) or {}
    lines.append(f"TAM: {ms.get('tam', 'N/A')} | SAM: {ms.get('sam', 'N/A')} | SOM: {ms.get('som', 'N/A')}")
    lines.append(f"Sizing Methodology: {ms.get('sizing_methodology', 'N/A')}")
    lines.append(f"Customer Pain: {_safe_get(mo, 'customer_pain')}")

    # Business Model
    bm = memo.get("business_model", {})
    lines.append(f"\nBusiness Model Summary: {_safe_get(bm, 'summary')}")
    lines.append(f"Revenue Type: {_safe_get(bm, 'revenue_type')} | Gross Margin: {_safe_get(bm, 'gross_margin_profile')}")

    # Product & Technology
    pt = memo.get("product_technology", {})
    lines.append(f"\nProduct Summary: {_safe_get(pt, 'summary')}")
    lines.append(f"TRL: {_safe_get(pt, 'maturity_level')} | Breakthrough: {_safe_get(pt, 'technical_breakthrough')}")

    # Traction
    tm = memo.get("traction_momentum", {})
    lines.append(f"\nTraction Summary: {_safe_get(tm, 'summary')}")
    lines.append(f"Revenue/Contracts: {_safe_get(tm, 'revenue_or_contracts')}")

    # Competitive Landscape
    cl = memo.get("competitive_landscape", {})
    lines.append(f"\nCompetitive Summary: {_safe_get(cl, 'summary')}")
    competitors = cl.get("real_competitors", [])
    if competitors:
        lines.append("Competitors:")
        for c in competitors:
            lines.append(f"  - {c.get('name', '?')} ({c.get('type', '?')}): {c.get('description', 'N/A')}")

    # Moat
    md = memo.get("moat_defensibility", {})
    lines.append(f"\nMoat Summary: {_safe_get(md, 'summary')}")

    # Risks
    rq = memo.get("risks_open_questions", {})
    lines.append(f"\nRisks Summary: {_safe_get(rq, 'summary')}")
    risks = rq.get("risks", [])
    if risks:
        lines.append("Key Risks:")
        for r in risks[:5]:
            lines.append(f"  - [{r.get('category', '?')}] {r.get('description', 'N/A')}")

    # Discrepancies (aggregated)
    all_discrepancies = []
    for section_key in ["management_team", "market_opportunity", "business_model",
                        "product_technology", "traction_momentum", "competitive_landscape",
                        "moat_defensibility", "risks_open_questions"]:
        section = memo.get(section_key, {})
        discs = section.get("discrepancies", [])
        if discs:
            all_discrepancies.extend(discs)
    if all_discrepancies:
        lines.append(f"\nDiscrepancies ({len(all_discrepancies)}):")
        for d in all_discrepancies[:5]:
            lines.append(f"  - {d}")

    return "\n".join(lines)


def _extract_moderate_context(memo: dict) -> str:
    """Extract summaries only (4-6 companies mode)."""
    name = memo.get("company_name", "Unknown")
    lines = [f"Company: {name}"]
    lines.append(f"Sector: {memo.get('sector', 'N/A')} | Stage: {memo.get('stage', 'N/A')}")

    es = memo.get("executive_summary", {})
    lines.append(f"One-liner: {_safe_get(es, 'one_liner')}")

    fm = _safe_get(es, "five_ms", default={})
    if isinstance(fm, dict):
        for key in ["management_team", "market_size", "model", "momentum", "moat"]:
            lines.append(f"  {key}: {fm.get(key, 'N/A')}")

    for section_key, label in [
        ("management_team", "Team"), ("market_opportunity", "Market"),
        ("business_model", "Business Model"), ("product_technology", "Product"),
        ("traction_momentum", "Traction"), ("competitive_landscape", "Competition"),
        ("moat_defensibility", "Moat"), ("risks_open_questions", "Risks"),
    ]:
        section = memo.get(section_key, {})
        lines.append(f"{label}: {_safe_get(section, 'summary')}")

    return "\n".join(lines)


def _extract_compact_context(memo: dict) -> str:
    """Extract executive summary + five M's only (7+ companies mode)."""
    name = memo.get("company_name", "Unknown")
    lines = [f"Company: {name}"]
    lines.append(f"Sector: {memo.get('sector', 'N/A')} | Stage: {memo.get('stage', 'N/A')}")

    es = memo.get("executive_summary", {})
    lines.append(f"One-liner: {_safe_get(es, 'one_liner')}")
    lines.append(f"Traction: {_safe_get(es, 'traction_summary')}")

    fm = _safe_get(es, "five_ms", default={})
    if isinstance(fm, dict):
        for key in ["management_team", "market_size", "model", "momentum", "moat"]:
            lines.append(f"  {key}: {fm.get(key, 'N/A')}")

    return "\n".join(lines)


def build_comparison_context(job_ids: list[str]) -> tuple[str, list[dict]]:
    """
    Build multi-memo context string for the comparison chat.

    Returns (context_string, list_of_loaded_memos).
    Dynamically compresses based on number of companies.
    """
    n = len(job_ids)
    if n <= 3:
        extractor = _extract_full_context
    elif n <= 6:
        extractor = _extract_moderate_context
    else:
        extractor = _extract_compact_context

    memos = []
    context_blocks = []
    for job_id in job_ids:
        memo = load_memo_data(job_id)
        if memo:
            memos.append(memo)
            block = extractor(memo)
            company = memo.get("company_name", "Unknown")
            context_blocks.append(f'<company name="{company}">\n{block}\n</company>')

    context = "\n\n".join(context_blocks)
    return context, memos


# ---------------------------------------------------------------------------
# Chat message builder
# ---------------------------------------------------------------------------

def build_comparison_messages(
    context: str,
    conversation_history: list[dict],
    user_message: str,
) -> list[dict]:
    """Build the messages array for the comparison chat API call."""
    messages = []

    if context:
        messages.append({
            "role": "user",
            "content": f"Here are the investment memos for the companies I want to compare:\n\n{context}\n\nI'll now ask you comparison questions.",
        })
        messages.append({
            "role": "assistant",
            "content": "I've reviewed all the investment memos. I'm ready to answer your comparison questions with objective, side-by-side facts.",
        })

    # Add conversation history (skip duplicate of current user message)
    history_to_include = conversation_history
    if (
        history_to_include
        and history_to_include[-1]["role"] == "user"
        and history_to_include[-1]["content"] == user_message
    ):
        history_to_include = history_to_include[:-1]

    for msg in history_to_include:
        messages.append({"role": msg["role"], "content": msg["content"]})

    messages.append({"role": "user", "content": user_message})
    return messages


# ---------------------------------------------------------------------------
# Streaming comparison chat
# ---------------------------------------------------------------------------

async def stream_comparison_response(
    comparison_id: str,
    user_message: str,
    user_email: str = None,
    model_id: str = CHAT_MODEL,
) -> AsyncGenerator[str, None]:
    """Generator that yields SSE events for a comparison chat response."""
    try:
        # 0. Guardrail pre-screen
        refusal = check_guardrail(user_message)
        if refusal:
            yield f"event: token\ndata: {json.dumps({'text': refusal})}\n\n"
            await save_comparison_message(comparison_id, "assistant", refusal)
            yield f"event: done\ndata: {{}}\n\n"
            return

        # 1. Load comparison to get job_ids
        comparison = await get_comparison(comparison_id)
        if not comparison:
            yield f"event: error\ndata: {json.dumps({'error': 'Comparison not found'})}\n\n"
            return

        job_ids = comparison["job_ids"]

        # 2. Build multi-memo context
        context, _ = build_comparison_context(job_ids)
        if not context:
            yield f"event: error\ndata: {json.dumps({'error': 'No memo data found for selected jobs'})}\n\n"
            return

        # 3. Load conversation history (last 10 messages)
        history = await get_comparison_history(comparison_id, limit=10)

        # 4. Build messages
        messages = build_comparison_messages(
            context=context,
            conversation_history=history,
            user_message=user_message,
        )

        # 5. Stream from the selected provider
        full_response = ""
        input_tokens = 0
        output_tokens = 0

        if model_id.startswith("gpt"):
            from openai import AsyncOpenAI
            openai_client = AsyncOpenAI()
            oai_messages = [{"role": "system", "content": COMPARISON_SYSTEM_PROMPT}] + messages
            stream = await openai_client.chat.completions.create(
                model=model_id,
                max_tokens=2048,
                messages=oai_messages,
                stream=True,
                stream_options={"include_usage": True},
            )
            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    text = chunk.choices[0].delta.content
                    full_response += text
                    yield f"event: token\ndata: {json.dumps({'text': text})}\n\n"
                if chunk.usage:
                    input_tokens = chunk.usage.prompt_tokens
                    output_tokens = chunk.usage.completion_tokens
        else:
            client = anthropic.Anthropic()
            with client.messages.stream(
                model=model_id,
                max_tokens=2048,
                system=COMPARISON_SYSTEM_PROMPT,
                messages=messages,
            ) as stream:
                for text in stream.text_stream:
                    full_response += text
                    yield f"event: token\ndata: {json.dumps({'text': text})}\n\n"
                final = stream.get_final_message()
                input_tokens = final.usage.input_tokens
                output_tokens = final.usage.output_tokens

        await log_token_usage(
            context_type="comparison_chat",
            context_id=comparison_id,
            user_email=user_email,
            model=model_id,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
        )
        credits = calculate_credits(model_id, input_tokens, output_tokens)
        await deduct_credits(user_email, credits)

        # 6. Save assistant message
        await save_comparison_message(comparison_id, "assistant", full_response)

        # 7. Done
        yield f"event: done\ndata: {{}}\n\n"

    except Exception as e:
        yield f"event: error\ndata: {json.dumps({'error': str(e)})}\n\n"


# ---------------------------------------------------------------------------
# DOCX Report Generation
# ---------------------------------------------------------------------------

def generate_comparison_report(comparison_id: str, job_ids: list[str], name: str = None, user_email: str = None) -> str:
    """
    Generate a comparison DOCX report with mechanical tables + LLM observations.

    Returns the path to the generated DOCX file.
    """
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    # Load all memos
    _, memos = build_comparison_context(job_ids)
    if not memos:
        raise ValueError("No memo data found for the selected jobs")

    company_names = [m.get("company_name", "Unknown") for m in memos]

    doc = Document()

    # --- Page setup ---
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)

    # --- Style helpers ---
    OLIVE = RGBColor(0x4F, 0x6D, 0x28)
    DARK = RGBColor(0x33, 0x33, 0x33)
    LIGHT_GRAY = RGBColor(0xF8, 0xFA, 0xFC)
    BODY_FONT = "Avenir Next LT Pro"
    HEADING_FONT = "Avenir Next LT Pro Demi"

    def set_cell_font(cell, text, bold=False, size=9, color=DARK):
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(str(text) if text else "N/A")
        run.font.name = BODY_FONT
        run.font.size = Pt(size)
        run.font.color.rgb = color
        run.bold = bold

    def add_heading_styled(text, level=1):
        h = doc.add_heading(text, level=level)
        for run in h.runs:
            run.font.name = HEADING_FONT
            run.font.color.rgb = OLIVE

    def shade_header_row(table):
        for cell in table.rows[0].cells:
            from docx.oxml.ns import qn
            shading = cell._element.get_or_add_tcPr()
            shading_elm = shading.makeelement(qn('w:shd'), {
                qn('w:fill'): 'F0F4E8',
                qn('w:val'): 'clear',
            })
            shading.append(shading_elm)

    def add_comparison_table(title, row_labels, data_extractor):
        """Build a side-by-side table: first col = row labels, subsequent cols = companies."""
        add_heading_styled(title, level=2)
        n_cols = 1 + len(memos)
        table = doc.add_table(rows=1 + len(row_labels), cols=n_cols)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.style = "Table Grid"

        # Header row
        set_cell_font(table.rows[0].cells[0], "", bold=True, size=9)
        for j, name in enumerate(company_names):
            set_cell_font(table.rows[0].cells[j + 1], name, bold=True, size=9, color=OLIVE)
        shade_header_row(table)

        # Data rows
        for i, label in enumerate(row_labels):
            row = table.rows[i + 1]
            set_cell_font(row.cells[0], label, bold=True, size=9)
            for j, memo in enumerate(memos):
                value = data_extractor(memo, label)
                set_cell_font(row.cells[j + 1], value, size=9)

        doc.add_paragraph("")  # spacing

    # ===================================================================
    # TITLE PAGE
    # ===================================================================
    title = doc.add_heading("Deal Comparison Report", level=0)
    for run in title.runs:
        run.font.name = HEADING_FONT
        run.font.color.rgb = OLIVE

    report_name = name or " vs ".join(company_names)
    p = doc.add_paragraph()
    run = p.add_run(report_name)
    run.font.name = BODY_FONT
    run.font.size = Pt(14)
    run.font.color.rgb = DARK

    p = doc.add_paragraph()
    run = p.add_run(f"Date: {date.today().isoformat()}  |  Companies: {len(memos)}")
    run.font.name = BODY_FONT
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    doc.add_page_break()

    # ===================================================================
    # SECTION 1: COMPANY SNAPSHOT
    # ===================================================================
    def snapshot_extractor(memo, label):
        mapping = {
            "One-Liner": lambda m: _safe_get(m, "executive_summary", "one_liner"),
            "Sector": lambda m: m.get("sector", "N/A"),
            "Stage": lambda m: m.get("stage", "N/A"),
            "Location": lambda m: m.get("location", "N/A"),
        }
        return mapping.get(label, lambda m: "N/A")(memo)

    add_comparison_table(
        "1. Company Snapshot",
        ["One-Liner", "Sector", "Stage", "Location"],
        snapshot_extractor,
    )

    # ===================================================================
    # SECTION 2: FIVE M'S
    # ===================================================================
    def five_ms_extractor(memo, label):
        fm = _safe_get(memo, "executive_summary", "five_ms", default={})
        if not isinstance(fm, dict):
            return "N/A"
        key_map = {
            "Management": "management_team",
            "Market": "market_size",
            "Model": "model",
            "Momentum": "momentum",
            "Moat": "moat",
        }
        return fm.get(key_map.get(label, ""), "N/A")

    add_comparison_table(
        "2. Five M's Comparison",
        ["Management", "Market", "Model", "Momentum", "Moat"],
        five_ms_extractor,
    )

    # ===================================================================
    # SECTION 3: MARKET SIZING
    # ===================================================================
    def market_extractor(memo, label):
        ms = _safe_get(memo, "market_opportunity", "market_sizing", default={})
        if not isinstance(ms, dict):
            return "N/A"
        key_map = {
            "TAM": "tam", "SAM": "sam", "SOM": "som",
            "Sizing Methodology": "sizing_methodology",
        }
        return ms.get(key_map.get(label, ""), "N/A")

    add_comparison_table(
        "3. Market Sizing",
        ["TAM", "SAM", "SOM", "Sizing Methodology"],
        market_extractor,
    )

    # ===================================================================
    # SECTION 4: TEAM PROFILES
    # ===================================================================
    add_heading_styled("4. Team Profiles", level=2)
    for memo in memos:
        company = memo.get("company_name", "Unknown")
        mt = memo.get("management_team", {})
        founders = mt.get("founders", [])

        p = doc.add_paragraph()
        run = p.add_run(company)
        run.font.name = HEADING_FONT
        run.font.size = Pt(11)
        run.font.color.rgb = OLIVE
        run.bold = True

        if founders:
            table = doc.add_table(rows=1 + len(founders), cols=3)
            table.style = "Table Grid"
            for ci, header in enumerate(["Name / Title", "Background", "Domain Credibility"]):
                set_cell_font(table.rows[0].cells[ci], header, bold=True, size=9, color=OLIVE)
            shade_header_row(table)
            for i, f in enumerate(founders):
                row = table.rows[i + 1]
                set_cell_font(row.cells[0], f"{f.get('name', '?')}\n{f.get('title', '?')}", size=9)
                set_cell_font(row.cells[1], f.get("background", "N/A"), size=9)
                set_cell_font(row.cells[2], f.get("domain_credibility", "N/A"), size=9)
        else:
            doc.add_paragraph("No founder data available.", style="List Bullet")

        gaps = mt.get("team_gaps", [])
        if gaps:
            p = doc.add_paragraph()
            run = p.add_run(f"Team Gaps: {', '.join(gaps)}")
            run.font.name = BODY_FONT
            run.font.size = Pt(9)
            run.italic = True

        doc.add_paragraph("")  # spacing

    # ===================================================================
    # SECTION 5: TRACTION
    # ===================================================================
    def traction_extractor(memo, label):
        tm = memo.get("traction_momentum", {})
        mapping = {
            "Revenue / Contracts": lambda m: _safe_get(m, "traction_momentum", "revenue_or_contracts"),
            "Key Milestones": lambda m: "; ".join(m.get("traction_momentum", {}).get("commercial_milestones", [])[:3]) or "N/A",
            "Fundraising": lambda m: "; ".join(m.get("traction_momentum", {}).get("fundraising_history", [])[:3]) or "N/A",
            "Pilots / Deployments": lambda m: "; ".join(m.get("traction_momentum", {}).get("pilots_deployments", [])[:3]) or "N/A",
        }
        return mapping.get(label, lambda m: "N/A")(memo)

    add_comparison_table(
        "5. Traction Snapshot",
        ["Revenue / Contracts", "Pilots / Deployments", "Key Milestones", "Fundraising"],
        traction_extractor,
    )

    # ===================================================================
    # SECTION 6: TECHNOLOGY MATURITY
    # ===================================================================
    def tech_extractor(memo, label):
        pt = memo.get("product_technology", {})
        mapping = {
            "TRL": lambda m: str(_safe_get(m, "product_technology", "maturity_level")),
            "Technical Breakthrough": lambda m: _safe_get(m, "product_technology", "technical_breakthrough"),
            "Key Performance Claims": lambda m: "; ".join(m.get("product_technology", {}).get("performance_claims", [])[:3]) or "N/A",
        }
        return mapping.get(label, lambda m: "N/A")(memo)

    add_comparison_table(
        "6. Technology Maturity",
        ["TRL", "Technical Breakthrough", "Key Performance Claims"],
        tech_extractor,
    )

    # ===================================================================
    # SECTION 7: RISK PROFILES
    # ===================================================================
    add_heading_styled("7. Risk Profiles", level=2)
    for memo in memos:
        company = memo.get("company_name", "Unknown")
        rq = memo.get("risks_open_questions", {})
        risks = rq.get("risks", [])

        p = doc.add_paragraph()
        run = p.add_run(company)
        run.font.name = HEADING_FONT
        run.font.size = Pt(11)
        run.font.color.rgb = OLIVE
        run.bold = True

        if risks:
            table = doc.add_table(rows=1 + min(len(risks), 5), cols=3)
            table.style = "Table Grid"
            for ci, header in enumerate(["Category", "Risk", "Mitigation"]):
                set_cell_font(table.rows[0].cells[ci], header, bold=True, size=9, color=OLIVE)
            shade_header_row(table)
            for i, r in enumerate(risks[:5]):
                row = table.rows[i + 1]
                set_cell_font(row.cells[0], r.get("category", "N/A"), size=9)
                set_cell_font(row.cells[1], r.get("description", "N/A"), size=9)
                set_cell_font(row.cells[2], r.get("mitigation", "N/A"), size=9)
        else:
            doc.add_paragraph("No structured risk data available.", style="List Bullet")

        doc.add_paragraph("")

    # ===================================================================
    # SECTION 8: COMPETITIVE OVERLAP
    # ===================================================================
    # Find competitors that appear in multiple companies' memos
    competitor_map = {}  # competitor_name -> [company_names]
    for memo in memos:
        company = memo.get("company_name", "Unknown")
        competitors = memo.get("competitive_landscape", {}).get("real_competitors", [])
        for c in competitors:
            cname = c.get("name", "").strip().lower()
            if cname:
                if cname not in competitor_map:
                    competitor_map[cname] = {"display_name": c.get("name", ""), "companies": []}
                competitor_map[cname]["companies"].append(company)

    shared = {k: v for k, v in competitor_map.items() if len(v["companies"]) > 1}

    add_heading_styled("8. Competitive Overlap", level=2)
    if shared:
        table = doc.add_table(rows=1 + len(shared), cols=2)
        table.style = "Table Grid"
        set_cell_font(table.rows[0].cells[0], "Shared Competitor", bold=True, size=9, color=OLIVE)
        set_cell_font(table.rows[0].cells[1], "Appears In Memos For", bold=True, size=9, color=OLIVE)
        shade_header_row(table)
        for i, (_, info) in enumerate(shared.items()):
            row = table.rows[i + 1]
            set_cell_font(row.cells[0], info["display_name"], size=9)
            set_cell_font(row.cells[1], ", ".join(info["companies"]), size=9)
    else:
        doc.add_paragraph("No shared competitors identified across the selected companies.")

    doc.add_paragraph("")

    # ===================================================================
    # SECTION 9: FACTUAL OBSERVATIONS (LLM-generated via Sonnet)
    # ===================================================================
    add_heading_styled("9. Factual Observations", level=2)

    # Build full context for the LLM
    full_context, _ = build_comparison_context(job_ids)
    prompt = OBSERVATIONS_PROMPT.format(n=len(memos))

    try:
        client = anthropic.Anthropic()
        response = client.messages.create(
            model=REPORT_MODEL,
            max_tokens=2048,
            # No temperature: REPORT_MODEL (Sonnet 5) rejects it as deprecated.
            system="You are a neutral analyst. Present only objective facts. Never rank or recommend.",
            messages=[
                {"role": "user", "content": f"{prompt}\n\n{full_context}"},
            ],
        )
        # Skip any ThinkingBlock ahead of the actual text answer (adaptive thinking).
        observations_text = next(b.text for b in response.content if b.type == "text")
        log_token_usage_sync(
            context_type="comparison_report",
            context_id=comparison_id,
            model=REPORT_MODEL,
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
        )
        credits = calculate_credits(REPORT_MODEL, response.usage.input_tokens, response.usage.output_tokens)
        deduct_credits_sync(user_email, credits)
    except Exception as e:
        observations_text = f"[Observations could not be generated: {e}]"

    # Parse observations into paragraphs, handling **bold** markers
    for line in observations_text.split("\n"):
        line = line.strip()
        if not line:
            continue
        if line.startswith("#"):
            # Markdown heading → styled subheading
            heading_text = line.lstrip("#").strip()
            p = doc.add_paragraph()
            run = p.add_run(heading_text)
            run.font.name = HEADING_FONT
            run.font.size = Pt(11)
            run.font.color.rgb = OLIVE
            run.bold = True
        elif line.startswith("- ") or line.startswith("* "):
            p = doc.add_paragraph(line[2:], style="List Bullet")
            for run in p.runs:
                run.font.name = BODY_FONT
                run.font.size = Pt(10)
        else:
            p = doc.add_paragraph()
            # Handle **bold** markers
            import re
            parts = re.split(r'(\*\*.*?\*\*)', line)
            for part in parts:
                if part.startswith("**") and part.endswith("**"):
                    run = p.add_run(part[2:-2])
                    run.bold = True
                else:
                    run = p.add_run(part)
                run.font.name = BODY_FONT
                run.font.size = Pt(10)
                run.font.color.rgb = DARK

    # ===================================================================
    # SAVE
    # ===================================================================
    output_dir = OUTPUT_DIR / "comparisons" / comparison_id
    output_dir.mkdir(parents=True, exist_ok=True)
    docx_path = output_dir / "comparison_report.docx"
    doc.save(str(docx_path))

    return str(docx_path)
