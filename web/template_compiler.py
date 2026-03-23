"""
Template compiler — Phase 1.4

Translates a TemplateConfig into the inputs extract_memo.py needs at generation
time: compiled prompts, augmented RAG queries, retrieval parameters, and
framework instructions.

Operates on strings, dicts, and TemplateConfig objects only. Does not import
from schemas.py or touch InvestmentMemo / specialist schema classes.
"""

import asyncio
import hashlib
from typing import Dict, List, Literal, Optional, Tuple

from web.section_registry import get_section
from web.template_schema import (
    CustomField,
    FrameworkConfig,
    OutputStyleConfig,
    SectionConfig,
    TemplateConfig,
)

# Module-level keyword cache (keyed by sha256[:12] of emphasis text).
# Cache is indefinite — emphasis only changes when the user edits the template.
_keyword_cache: Dict[str, str] = {}

_STOP_WORDS = frozenset([
    "about", "after", "also", "always", "before", "between", "every", "first",
    "from", "have", "their", "there", "these", "those", "through", "under",
    "where", "whether", "which", "while", "with", "within", "would",
])

_FRAMEWORK_FALLBACK = (
    "The Five M's section in this memo should reflect the standard 5 M's "
    "framework: Management, Market, Model, Momentum, Moat. Synthesize each "
    "dimension in 1-2 sentences from the relevant specialist sections. "
    "Do NOT include citation markers in the framework summary rows."
)


# =============================================================================
# T19 — compile_section_prompt
# =============================================================================

def compile_section_prompt(
    section_config: SectionConfig,
    base_prompt: str,
) -> str:
    """
    Appends a fund-specific emphasis block to base_prompt when emphasis is set.
    Returns base_prompt unchanged when emphasis is None.
    """
    if section_config.emphasis is None:
        return base_prompt

    emphasis = section_config.emphasis[:500]  # defensive truncation
    return (
        base_prompt
        + "\n\n---\nFUND-SPECIFIC EMPHASIS (apply to this section only):\n"
        + emphasis
        + "\n---"
    )


# =============================================================================
# T20 — compile_rag_query
# =============================================================================

async def compile_rag_query(
    section_config: SectionConfig,
    base_queries: List[str],
    cache: Optional[dict] = None,
) -> List[str]:
    """
    Augments base_queries with a keyword string derived from section emphasis.

    Uses a two-tier strategy:
      Tier 1 — LLM extraction (claude-haiku, 3s timeout)
      Tier 2 — Fallback token extraction (synchronous, never fails)

    Results are cached by sha256[:12] of emphasis.
    """
    if section_config.emphasis is None:
        return base_queries

    emphasis = section_config.emphasis
    cache_dict = cache if cache is not None else _keyword_cache
    cache_key = hashlib.sha256(emphasis.encode()).hexdigest()[:12]

    if cache_key in cache_dict:
        return list(base_queries) + [cache_dict[cache_key]]

    # Tier 1 — LLM extraction
    keyword_string: Optional[str] = None
    try:
        import anthropic
        import json

        client = anthropic.Anthropic()
        loop = asyncio.get_running_loop()

        response = await asyncio.wait_for(
            loop.run_in_executor(
                None,
                lambda: client.messages.create(
                    model="claude-haiku-4-5-20251001",
                    max_tokens=200,
                    messages=[{
                        "role": "user",
                        "content": (
                            "Extract 3-5 high-signal search terms from this analyst "
                            "instruction that would improve document retrieval. Return "
                            f"only a JSON array of strings, nothing else: {emphasis}"
                        ),
                    }],
                ),
            ),
            timeout=3.0,
        )

        terms = json.loads(response.content[0].text.strip())
        if isinstance(terms, list) and terms:
            keyword_string = " ".join(str(t) for t in terms[:5])
    except Exception:
        pass

    # Tier 2 — Fallback (synchronous, never fails)
    if not keyword_string:
        tokens = emphasis.split()
        tokens = [t for t in tokens if len(t) > 4 and t.lower() not in _STOP_WORDS]
        tokens_by_len = sorted(tokens, key=len, reverse=True)[:5]
        keyword_string = " ".join(tokens_by_len) if tokens_by_len else emphasis[:50]

    cache_dict[cache_key] = keyword_string
    return list(base_queries) + [keyword_string]


# =============================================================================
# T21 — depth_to_retrieval_params
# =============================================================================

_TARGET_LENGTH_MULTIPLIERS = {
    "concise": 0.4,
    "standard": 1.0,
    "comprehensive": 1.5,
}


def depth_to_retrieval_params(
    depth: Literal["snapshot", "standard", "deep_dive"],
    section_id: str,
    target_length: str = "standard",
) -> dict:
    """
    Returns retrieval parameters (top_k, output token budget, multi-query flag)
    scaled from the RAGConfig base values for the given section and depth.

    target_length applies a global multiplier to max_output_tokens only.
    """
    from rag_config import RAGConfig

    # Use "unused" to bypass OPENAI_API_KEY check — we only need top_k values.
    cfg = RAGConfig(openai_api_key="unused")

    # RAGConfig.section_top_k is keyed by canonical display name, not section_id.
    defn = get_section(section_id)
    lookup_key = defn.canonical_name if defn else section_id
    base_top_k = cfg.section_top_k.get(lookup_key, cfg.top_k_retrieval)

    length_mult = _TARGET_LENGTH_MULTIPLIERS.get(target_length, 1.0)

    if depth == "snapshot":
        scaled = max(int(base_top_k * 0.4), 3)
        return {
            "top_k_per_query": scaled,
            "total_top_k": scaled,
            "max_output_tokens": int(800 * length_mult),
            "use_multi_query": False,
        }
    elif depth == "standard":
        return {
            "top_k_per_query": base_top_k,
            "total_top_k": base_top_k,
            "max_output_tokens": int(2000 * length_mult),
            "use_multi_query": False,
        }
    else:  # deep_dive
        scaled = int(base_top_k * 1.6)
        return {
            "top_k_per_query": scaled,
            "total_top_k": scaled,
            "max_output_tokens": int(3500 * length_mult),
            "use_multi_query": True,
        }


# =============================================================================
# T22 — compile_framework_prompt
# =============================================================================

def compile_framework_prompt(
    framework_config: Optional[FrameworkConfig],
) -> str:
    """
    Generates the framework instructions block for the synthesis agent.

    When framework_config is None, returns the standard 5 M's fallback text.
    When provided, generates a custom dimensions block with per-dimension
    source section constraints.
    """
    if framework_config is None:
        return _FRAMEWORK_FALLBACK

    lines = [f"EVALUATION FRAMEWORK: {framework_config.name}"]
    if framework_config.description:
        lines.append(framework_config.description)
    lines.append("")
    lines.append(
        "The framework summary table in this memo uses the following dimensions. "
        "For each dimension, synthesize ONLY from the sections listed as sources:"
    )
    lines.append("")

    sorted_dims = sorted(framework_config.dimensions, key=lambda d: d.order)
    for dim in sorted_dims:
        sources = ", ".join(dim.source_sections)
        lines.append(f"{dim.display_name}")
        lines.append(f"(sources: {sources})")
        lines.append(f"  {dim.description}")
        lines.append("")

    lines.append(
        "Do NOT include citation markers in the framework summary rows. "
        "Each dimension summary must be 1-2 sentences."
    )
    return "\n".join(lines)


# =============================================================================
# T23 — get_runnable_section_configs
# =============================================================================

def get_runnable_section_configs(
    template_config: TemplateConfig,
) -> Tuple[List[SectionConfig], List[str]]:
    """
    Returns (runnable_sections, skipped_notes).

    runnable_sections: sections where is_runnable == True (active + enabled).
    skipped_notes: one human-readable note per enabled section that cannot run
                   because its prompt_status is not "active".
    """
    runnable_sections = template_config.get_runnable_sections()
    runnable_ids = {s.section_id for s in runnable_sections}

    skipped_notes: List[str] = []
    for section in template_config.get_enabled_sections():
        if section.section_id not in runnable_ids:
            skipped_notes.append(
                f"[{section.display_name}] was included in your template but is not "
                f"yet available — its specialist prompt is {section.prompt_status}. "
                "This section will be added to your memo when it becomes active."
            )

    return runnable_sections, skipped_notes


# =============================================================================
# T24 — build_custom_field_prompt_addendum
# =============================================================================

def build_custom_field_prompt_addendum(
    custom_fields: List[CustomField],
) -> str:
    """
    Returns a prompt injection block for additional extraction fields.
    Returns empty string when custom_fields is empty.
    """
    if not custom_fields:
        return ""

    lines = [
        "\n\nADDITIONAL EXTRACTION FIELDS (include in your JSON response "
        "alongside the standard schema fields):"
    ]
    for field in custom_fields:
        lines.append(f'\n"{field.field_id}": {field.display_name}')
        lines.append(f"  Type: {field.field_type}")
        lines.append(f"  Instructions: {field.description}")

    return "\n".join(lines)


# =============================================================================
# T26 — compile_template_for_generation
# =============================================================================

async def compile_template_for_generation(
    template_config: TemplateConfig,
    base_specialist_prompts: dict,
    base_section_queries: dict,
    keyword_cache: Optional[dict] = None,
) -> dict:
    """
    Single call site that assembles all compiled inputs for memo generation.

    Returns a dict with keys:
      runnable_sections, skipped_notes, compiled_prompts, compiled_queries,
      retrieval_params, framework_prompt_block, output_style, generation_defaults
    """
    runnable_sections, skipped_notes = get_runnable_section_configs(template_config)

    compiled_prompts: Dict[str, str] = {}
    compiled_queries: Dict[str, List[str]] = {}
    retrieval_params: Dict[str, dict] = {}

    for section in runnable_sections:
        sid = section.section_id

        # a. Compiled prompt (emphasis block + custom field addendum)
        base_prompt = base_specialist_prompts.get(section.specialist_prompt_key, "")
        compiled_prompts[sid] = compile_section_prompt(section, base_prompt)
        if section.custom_fields:
            compiled_prompts[sid] += build_custom_field_prompt_addendum(
                section.custom_fields
            )

        # b. Compiled queries (base + optional emphasis keyword string)
        base_queries = base_section_queries.get(
            sid,
            base_section_queries.get(section.specialist_prompt_key, []),
        )
        compiled_queries[sid] = await compile_rag_query(
            section, base_queries, keyword_cache
        )

        # c. Retrieval parameters scaled by depth and target_length
        retrieval_params[sid] = depth_to_retrieval_params(
            section.depth,
            sid,
            template_config.output_style.target_length,
        )

    return {
        "runnable_sections": runnable_sections,
        "skipped_notes": skipped_notes,
        "compiled_prompts": compiled_prompts,
        "compiled_queries": compiled_queries,
        "retrieval_params": retrieval_params,
        "framework_prompt_block": compile_framework_prompt(template_config.framework),
        "output_style": template_config.output_style,
        "generation_defaults": template_config.generation_defaults,
    }
