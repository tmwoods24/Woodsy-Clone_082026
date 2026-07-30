"""
Memo Analyzer — Phase 2.5

Analyzes an uploaded investment memo and produces a TemplateConfig
tailored to the memo's structure and content.

All functions are synchronous — this module is called from a background thread.
"""

import json
import logging
import re
import sys
import os
from datetime import datetime
from pathlib import Path
from typing import Optional

MATCH_CONFIDENCE_THRESHOLD = 0.65
ANALYSIS_MODEL = "claude-sonnet-5"
HAIKU_MODEL = "claude-haiku-4-5-20251001"
MIN_EXTRACTABLE_SECTIONS = 2

logger = logging.getLogger(__name__)


class PartialAnalysisError(ValueError):
    """Raised when a memo produces fewer than MIN_EXTRACTABLE_SECTIONS chunks."""
    pass


def _strip_json_fences(text: str) -> str:
    """Strip markdown code fences from LLM JSON responses."""
    text = text.strip()
    if text.startswith("```"):
        # Remove opening fence (```json or ```)
        text = text[text.index("\n") + 1:]
    if text.endswith("```"):
        text = text[:text.rindex("```")]
    return text.strip()


# =============================================================================
# Text extraction
# =============================================================================

def extract_memo_text(file_path: str) -> tuple[str, list[dict]]:
    """
    Parse a PDF or DOCX memo into full text and a list of section chunk dicts.

    Returns:
        (full_text, section_chunks) where section_chunks is a list of
        {"title": str, "content": str, "page": int | None}

    Raises:
        ValueError: unsupported file extension
        PartialAnalysisError: fewer than MIN_EXTRACTABLE_SECTIONS chunks produced
    """
    path = Path(file_path)
    ext = path.suffix.lower()
    if ext not in (".pdf", ".docx"):
        raise ValueError(f"Unsupported file extension: {ext!r}. Only .pdf and .docx are accepted.")

    # Ensure the project root is on sys.path so ingest.py is importable
    project_root = str(Path(__file__).parent.parent)
    if project_root not in sys.path:
        sys.path.insert(0, project_root)

    from ingest import parse_pdf, parse_docx

    if ext == ".pdf":
        chunks = parse_pdf(path, chunk_by_page=True)
    else:
        chunks = parse_docx(path, chunk_by_heading=True)

    if len(chunks) < MIN_EXTRACTABLE_SECTIONS:
        raise PartialAnalysisError(
            f"We could extract {len(chunks)} section(s) from your memo. "
            "Consider using the guided route for a more complete starting point."
        )

    full_text = "\n\n".join(c.content for c in chunks)
    section_chunks = [
        {
            "title": c.section_title or "Unknown",
            "content": c.content,
            "page": c.page_or_slide,
        }
        for c in chunks
    ]
    return full_text, section_chunks


# =============================================================================
# Structure extraction
# =============================================================================

def extract_memo_structure(full_text: str, stage: str = "", focus_category: str = "") -> dict:
    """
    Single LLM call to extract the memo's section structure, framework hints,
    citation style, tone, and word count.

    Raises:
        ValueError: if JSON parsing fails after one retry
    """
    import anthropic

    client = anthropic.Anthropic()
    truncated = full_text[:80_000]

    system_prompt = (
        "You are an expert VC investment analyst. You will be given the full text of an investment memo.\n"
        "Extract the memo's structure and return ONLY a valid JSON object — no preamble, no markdown fences."
    )
    if stage or focus_category:
        system_prompt += (
            f"\nFund context: {stage} stage investor focused on "
            f"{focus_category.replace('_', ' ')}."
        )
    user_prompt = (
        "Analyze this investment memo and return a JSON object with exactly these keys:\n\n"
        '"sections": array of objects, each with:\n'
        '  - "name": the section heading as it appears in the memo (string)\n'
        '  - "order": integer starting from 1\n'
        '  - "content_sample": first 400 characters of the section body (string)\n\n'
        '"framework": object with:\n'
        '  - "name": name of the evaluation framework if identifiable, else null\n'
        '  - "dimensions": array of dimension names found in any summary table (may be empty)\n\n'
        '"citation_style": one of "inline", "footnote", "endnote", "none" — your best assessment\n\n'
        '"tone": one of "formal", "analytical", "conversational" — your best assessment\n\n'
        '"total_word_count": approximate integer\n\n'
        '"inferred_tech_stack": array of 1-3 strings from ["hardware", "software", "ai-ml", "marketplace", "biotech"] — best assessment of primary tech stack(s)\n\n'
        '"inferred_sub_vertical": the most specific sub-vertical within the focus area as a short string, or null\n\n'
        "Return only the JSON object.\n\n"
        f"MEMO TEXT:\n{truncated}"
    )

    def _call(extra_instruction: str = "") -> str:
        prompt = user_prompt if not extra_instruction else user_prompt + f"\n\n{extra_instruction}"
        response = client.messages.create(
            model=ANALYSIS_MODEL,
            max_tokens=4096,
            messages=[{"role": "user", "content": prompt}],
            system=system_prompt,
        )
        # Skip any ThinkingBlock ahead of the actual text answer (adaptive thinking).
        return next(b.text for b in response.content if b.type == "text").strip()

    raw = _strip_json_fences(_call())
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        raw2 = _strip_json_fences(_call("IMPORTANT: Return only a valid JSON object with no preamble or markdown."))
        try:
            return json.loads(raw2)
        except json.JSONDecodeError as e:
            raise ValueError(f"Structure extraction failed: LLM returned unparseable response: {e}")


# =============================================================================
# Section matching
# =============================================================================

_STOP_WORDS = {"the", "and", "or", "of", "a", "an", "in", "for", "to", "with"}


def _normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9 ]+", " ", text.lower()).strip()


def _section_match_score(extracted_name: str, canonical_name: str) -> float:
    """
    Compute a match score between an extracted section name and a canonical name.

    Scoring (highest applicable rule wins):
      1.0  — exact match after normalization
      0.9  — all non-stop words of canonical_name present in extracted_name
      0.5 per word (capped at 0.8) — any non-stop word of canonical_name in extracted_name
      0.0  — no word overlap
    """
    norm_extracted = _normalize(extracted_name)
    norm_canonical = _normalize(canonical_name.replace("_", " "))

    if norm_extracted == norm_canonical:
        return 1.0

    extracted_words = set(norm_extracted.split())
    canonical_words = [w for w in norm_canonical.split() if w not in _STOP_WORDS]

    if not canonical_words:
        return 0.0

    matches = [w for w in canonical_words if w in extracted_words]

    if len(matches) == len(canonical_words):
        return 0.9

    if matches:
        return min(0.5 * len(matches), 0.8)

    return 0.0


def match_sections_to_registry(extracted_sections: list[dict]) -> list[dict]:
    """
    For each extracted section, find the best-matching registry entry.

    Returns a list of match result dicts with keys:
        extracted_name, order, content_sample, matched, section_id,
        canonical_name, match_score, low_confidence
    """
    from web.section_registry import get_all_sections
    registry = get_all_sections()

    results = []
    for section in extracted_sections:
        name = section.get("name", "")
        order = section.get("order", 0)
        content_sample = section.get("content_sample", "")

        best_score = 0.0
        best_entry = None

        for sid, defn in registry.items():
            score = _section_match_score(name, defn.canonical_name)
            if score > best_score:
                best_score = score
                best_entry = defn

        if best_score >= MATCH_CONFIDENCE_THRESHOLD and best_entry is not None:
            results.append({
                "extracted_name": name,
                "order": order,
                "content_sample": content_sample,
                "matched": True,
                "section_id": best_entry.section_id,
                "canonical_name": best_entry.canonical_name,
                "match_score": best_score,
                "low_confidence": best_score < 0.85,
            })
        else:
            results.append({
                "extracted_name": name,
                "order": order,
                "content_sample": content_sample,
                "matched": False,
                "section_id": None,
                "canonical_name": None,
                "match_score": best_score,
                "low_confidence": False,
            })

    return results


# =============================================================================
# Emphasis inference
# =============================================================================

def infer_section_emphasis(section_id: str, canonical_name: str,
                            content_sample: str,
                            investor_profile: dict = None) -> Optional[str]:
    """
    Use Haiku to infer a 1-2 sentence emphasis instruction for a matched section.
    Returns None on any failure (timeout, API error, etc.).
    """
    import anthropic

    try:
        client = anthropic.Anthropic()

        profile_context = ""
        if investor_profile:
            parts = []
            if investor_profile.get("stage"):
                parts.append(f"{investor_profile['stage']} stage")
            if investor_profile.get("focus_category"):
                parts.append(f"{investor_profile['focus_category'].replace('_', ' ')} focused")
            tech_stack = investor_profile.get("tech_stack") or []
            if tech_stack:
                parts.append(f"tech stack: {', '.join(tech_stack)}")
            if parts:
                profile_context = f"Fund profile: {', '.join(parts)}.\n\n"

        prompt = (
            f'You are helping configure a VC investment memo template for a fund.\n\n'
            f'{profile_context}'
            f'Below is a section called "{canonical_name}" from one of the fund\'s existing memos. '
            f'The memo covers a specific portfolio company — ignore all company-specific details '
            f'(product names, technologies, markets, financials). Instead, study HOW the analyst '
            f'approached this section: what analytical questions they asked, what dimensions they '
            f'probed, what risks they surfaced, what evidence they sought.\n\n'
            f'SECTION CONTENT:\n---\n{content_sample}\n---\n\n'
            f'Write a single emphasis instruction (1-2 sentences, max 200 characters) that captures '
            f'this fund\'s analytical priorities for "{canonical_name}" in a way that would apply to '
            f'ANY company in their portfolio — not just this one. Write it as an instruction starting '
            f'with an action verb.\n\n'
            f'Good example (transferable): "Probe whether founders have operator-profile experience '
            f'in the target industry and flag any bandwidth concerns from parallel commitments."\n'
            f'Bad example (company-specific): "Assess the cementitious chemistry differentiation '
            f'and quantify carbon reduction versus Portland cement."\n\n'
            f'Return only the instruction string — no quotes, no explanation.'
        )
        response = client.messages.create(
            model=HAIKU_MODEL,
            max_tokens=100,
            messages=[{"role": "user", "content": prompt}],
            timeout=5.0,
        )
        result = response.content[0].text.strip()
        if len(result) <= 200:
            return result
        # Truncate at last sentence boundary before 200 chars
        truncated = result[:200]
        last_period = truncated.rfind(".")
        last_excl = truncated.rfind("!")
        last_question = truncated.rfind("?")
        boundary = max(last_period, last_excl, last_question)
        if boundary > 0:
            return truncated[: boundary + 1]
        return truncated
    except Exception:
        return None


# =============================================================================
# Novel section prompt generation
# =============================================================================

def generate_novel_section_prompt(section_name: str, content_sample: str) -> str:
    """
    Use ANALYSIS_MODEL to generate a full specialist prompt for a novel section.
    """
    import anthropic

    project_root = str(Path(__file__).parent.parent)
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
    from specialist_prompts import BASE_RULES

    client = anthropic.Anthropic()
    prompt = (
        "You are building a specialist LLM prompt for a VC investment memo generation system.\n\n"
        "The system has existing specialist prompts that follow this structure:\n"
        "1. Role definition (\"You are a [specialist type] analyst...\")\n"
        "2. BASE_RULES injection (provided below)\n"
        "3. ANALYTICAL FRAMEWORK section (numbered analytical steps)\n"
        "4. QUALITY CRITERIA section (what good analysis looks like)\n"
        "5. COMMON PITFALLS section (what to avoid)\n\n"
        f"BASE_RULES to embed:\n---\n{BASE_RULES}\n---\n\n"
        f'Write a specialist prompt for a new section called "{section_name}".\n'
        "Here is a sample of content from a real memo's version of this section:\n"
        f"---\n{content_sample}\n---\n\n"
        "Follow the structure above exactly. The prompt will be used to instruct an LLM to extract "
        "and analyze this section from a company's data room. Return only the specialist prompt text."
    )
    response = client.messages.create(
        model=ANALYSIS_MODEL,
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
    )
    # Skip any ThinkingBlock ahead of the actual text answer (adaptive thinking).
    return next(b.text for b in response.content if b.type == "text")


# =============================================================================
# Template assembly
# =============================================================================

def assemble_template_config(match_results: list[dict], emphasis_map: dict[str, str],
                              structure: dict):
    """
    Build a TemplateConfig from analysis outputs.

    match_results: output of match_sections_to_registry
    emphasis_map: {section_id: emphasis_string}
    structure: output of extract_memo_structure
    """
    from web.template_schema import (
        TemplateConfig, SectionConfig, FrameworkConfig, FrameworkDimension,
        OutputStyleConfig,
    )
    from pydantic import ValidationError

    sections = []
    order = 1
    for r in match_results:
        if not r["matched"]:
            continue
        sec = SectionConfig(
            section_id=r["section_id"],
            order=order,
            enabled=True,
            emphasis=emphasis_map.get(r["section_id"]),
        )
        sections.append(sec)
        order += 1

    # Add novel sections (matched=False, section_id generated by caller)
    for r in match_results:
        if r["matched"] or r["section_id"] is None:
            continue
        try:
            sec = SectionConfig(
                section_id=r["section_id"],
                order=order,
                enabled=True,
            )
            sections.append(sec)
            order += 1
        except Exception:
            pass  # novel section not yet in registry — skip

    if not sections:
        # Fallback: at least one enabled section required by validator
        # If we truly have nothing, create a minimal valid template
        from web.section_registry import get_active_sections
        fallback_id = next(iter(get_active_sections()))
        sections = [SectionConfig(section_id=fallback_id, order=1, enabled=True)]

    # Framework
    framework = None
    fw_data = structure.get("framework", {}) or {}
    dimensions = fw_data.get("dimensions") or []
    if isinstance(dimensions, list) and 3 <= len(dimensions) <= 7:
        try:
            framework = FrameworkConfig(
                name=fw_data.get("name") or "Extracted Framework",
                dimensions=[
                    FrameworkDimension(
                        display_name=str(d)[:40],
                        description=str(d)[:200],
                        source_sections=[sections[0].section_id],  # placeholder
                        order=i + 1,
                    )
                    for i, d in enumerate(dimensions)
                ],
            )
        except (ValidationError, Exception):
            framework = None

    # Output style
    citation_map = {"inline": "inline", "footnote": "footnote", "none": "none"}
    tone_map = {"formal": "neutral_analytical", "analytical": "neutral_analytical",
                "conservative": "conservative", "direct": "direct",
                "conversational": "direct", "neutral_analytical": "neutral_analytical"}
    citation_style = citation_map.get(structure.get("citation_style", ""), "inline")
    tone = tone_map.get(structure.get("tone", ""), "neutral_analytical")
    output_style = OutputStyleConfig(citation_style=citation_style, tone=tone)

    name = f"Imported Memo — {datetime.utcnow().strftime('%b %d %Y')}"
    return TemplateConfig(
        name=name,
        sections=sections,
        framework=framework,
        output_style=output_style,
    )


# =============================================================================
# Notification stub
# =============================================================================

def notify_user_section_approved(user_email: str, section_id: str,
                                  canonical_name: str) -> None:
    """Stub: log the approval notification. Email delivery is deferred."""
    logger.info(
        "Novel section approved — user=%s section_id=%s canonical_name=%r",
        user_email, section_id, canonical_name,
    )


# =============================================================================
# Main orchestrator
# =============================================================================

def run_memo_analysis(job_id: str, file_path: str, user_email: str,
                      stage: str = "", focus_category: str = "") -> None:
    """
    Main analysis orchestrator. Runs in a background thread.
    Uses update_memo_analysis_job_sync for all progress updates.
    """
    from web.database import (
        update_memo_analysis_job_sync,
        create_novel_section_sync,
        create_template,
    )
    import asyncio

    def _update(**fields):
        update_memo_analysis_job_sync(job_id, **fields)

    # ── Step 1: Extract text ──────────────────────────────────────────────────
    _update(status="processing", progress_pct=5, current_step="Extracting text")
    try:
        full_text, section_chunks = extract_memo_text(file_path)
    except PartialAnalysisError as e:
        result = {
            "partial_analysis": True,
            "sections_matched": 0,
            "sections_novel": 0,
            "message": str(e),
        }
        _update(
            status="completed",
            progress_pct=100,
            current_step="Done",
            result_json=json.dumps(result),
            completed_at=datetime.utcnow().isoformat(),
        )
        return
    except Exception as e:
        _update(status="failed", error=str(e), progress_pct=0)
        return

    # ── Step 2: Extract structure ─────────────────────────────────────────────
    _update(progress_pct=20, current_step="Extracting memo structure")
    try:
        structure = extract_memo_structure(full_text, stage=stage, focus_category=focus_category)
    except Exception as e:
        _update(status="failed", error=str(e))
        return

    extracted_sections = structure.get("sections") or []
    inferred_tech_stack = structure.get("inferred_tech_stack") or []
    inferred_sub_vertical = structure.get("inferred_sub_vertical") or ""
    investor_profile = {
        "stage": stage,
        "focus_category": focus_category,
        "tech_stack": inferred_tech_stack,
        "sub_vertical": inferred_sub_vertical,
    }

    # ── Step 3: Match sections ────────────────────────────────────────────────
    _update(progress_pct=40, current_step="Matching sections to registry")
    match_results = match_sections_to_registry(extracted_sections)

    # ── Step 4: Infer emphasis ────────────────────────────────────────────────
    _update(progress_pct=50, current_step="Inferring section emphasis")
    emphasis_map: dict[str, str] = {}
    matched = [r for r in match_results if r["matched"]]
    from concurrent.futures import ThreadPoolExecutor, as_completed
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = {
            executor.submit(
                infer_section_emphasis,
                m["section_id"],
                m["canonical_name"],
                m["content_sample"],
                investor_profile,
            ): m["section_id"]
            for m in matched
        }
        for future in as_completed(futures):
            section_id = futures[future]
            emphasis = future.result()
            if emphasis:
                emphasis_map[section_id] = emphasis

    # ── Step 5: Process novel sections ───────────────────────────────────────
    _update(progress_pct=65, current_step="Processing novel sections")
    novel_section_ids: list[str] = []
    for r in match_results:
        if r["matched"]:
            continue
        raw_name = r["extracted_name"]
        section_id = re.sub(r"[^a-z0-9]+", "_", raw_name.lower()).strip("_")
        if not section_id:
            continue
        r["section_id"] = section_id  # store generated ID back for assembly
        try:
            prompt = generate_novel_section_prompt(raw_name, r["content_sample"])
        except Exception:
            prompt = ""
        create_novel_section_sync(
            section_id=section_id,
            canonical_name=raw_name,
            specialist_prompt=prompt,
            sample_content=r["content_sample"][:500],
            draft_description=f"Novel section detected from uploaded memo: {raw_name}",
            source_memo_job_id=job_id,
        )
        novel_section_ids.append(section_id)

    # ── Step 6: Assemble template ─────────────────────────────────────────────
    _update(progress_pct=80, current_step="Assembling template")
    try:
        template_config = assemble_template_config(match_results, emphasis_map, structure)
        config_dict = template_config.to_versioned_dict()
        # create_template is async — run it in a new event loop
        loop = asyncio.new_event_loop()
        try:
            row = loop.run_until_complete(
                create_template(user_email, config_dict, is_system=False)
            )
        finally:
            loop.close()
        template_id = row["id"]
    except Exception as e:
        _update(status="failed", error=f"Template assembly failed: {e}")
        return

    # ── Step 7: Done ──────────────────────────────────────────────────────────
    sections_matched = sum(1 for r in match_results if r["matched"])
    sections_novel = len(novel_section_ids)
    low_confidence = [
        {"extracted_name": r["extracted_name"], "matched_to": r["canonical_name"],
         "score": r["match_score"]}
        for r in match_results
        if r["matched"] and r.get("low_confidence")
    ]

    result = {
        "template_id": template_id,
        "sections_matched": sections_matched,
        "sections_novel": sections_novel,
        "novel_section_ids": novel_section_ids,
        "low_confidence_matches": low_confidence,
        "framework_extracted": template_config.framework is not None,
        "word_count": structure.get("total_word_count", 0),
        "partial_analysis": sections_matched < MIN_EXTRACTABLE_SECTIONS,
        "inferred_tech_stack": inferred_tech_stack,
        "inferred_sub_vertical": inferred_sub_vertical,
        "stage": stage,
        "focus_category": focus_category,
    }
    _update(
        status="completed",
        progress_pct=100,
        current_step="Done",
        result_json=json.dumps(result),
        template_id=template_id,
        completed_at=datetime.utcnow().isoformat(),
    )


# =============================================================================
# Confirm / re-run emphasis with verified investor profile
# =============================================================================

def re_run_emphasis_with_profile(result: dict, confirmed_profile: dict,
                                  user_email: str) -> str:
    """
    Re-run emphasis inference using a confirmed investor profile, then patch
    the emphasis fields on the existing template in-place.

    Returns the template_id string.
    """
    import asyncio
    from concurrent.futures import ThreadPoolExecutor, as_completed
    from web.database import get_template, update_template

    template_id = result["template_id"]

    # ── Fetch the existing template config ───────────────────────────────────
    loop = asyncio.new_event_loop()
    try:
        template_row = loop.run_until_complete(get_template(template_id))
    finally:
        loop.close()

    if template_row is None:
        raise ValueError(f"Template {template_id} not found")

    config_dict = json.loads(template_row["config"])

    # ── Reconstruct minimal match_results from enabled sections ──────────────
    sections = config_dict.get("sections") or []
    match_results = [
        {
            "matched": True,
            "section_id": s["section_id"],
            "canonical_name": s["section_id"].replace("_", " ").title(),
            "content_sample": "",
        }
        for s in sections
        if s.get("enabled", True)
    ]

    # ── Re-run emphasis in parallel ───────────────────────────────────────────
    emphasis_map: dict[str, str] = {}
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = {
            executor.submit(
                infer_section_emphasis,
                m["section_id"],
                m["canonical_name"],
                m["content_sample"],
                confirmed_profile,
            ): m["section_id"]
            for m in match_results
        }
        for future in as_completed(futures):
            section_id = futures[future]
            emphasis = future.result()
            if emphasis:
                emphasis_map[section_id] = emphasis

    # ── Patch emphasis on existing config and save ────────────────────────────
    for s in sections:
        sid = s.get("section_id")
        if sid in emphasis_map:
            s["emphasis"] = emphasis_map[sid]

    loop = asyncio.new_event_loop()
    try:
        loop.run_until_complete(update_template(template_id, config_dict, user_email))
    finally:
        loop.close()

    return template_id
