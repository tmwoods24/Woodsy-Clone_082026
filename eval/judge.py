"""Core LLM-as-judge evaluation logic."""

import json
import re
import time
from typing import List

from eval.config import EvalConfig
from eval.schemas import (
    InformationInventory,
    SectionEvaluation,
    CrossSectionInsights,
)
from eval.prompts import (
    INVENTORY_SYSTEM_PROMPT,
    INVENTORY_USER_PROMPT,
    SECTION_EVAL_SYSTEM_PROMPT,
    SECTION_EVAL_USER_PROMPT,
    SYNTHESIS_SYSTEM_PROMPT,
    SYNTHESIS_USER_PROMPT,
    RUBRICS,
)
from schemas import DocumentChunk

# Models that reject `temperature` (deprecated in favor of adaptive thinking / effort).
_TEMPERATURE_REJECTING_MODELS = {"claude-sonnet-5", "claude-opus-5"}


class JudgeLLM:
    """Wrapper for the judge model, supporting both Anthropic and OpenAI."""

    def __init__(self, config: EvalConfig):
        self.config = config
        self.total_calls = 0
        self.total_tokens = 0

        if config.judge_provider == "anthropic":
            import anthropic
            self.client = anthropic.Anthropic(api_key=config.anthropic_api_key)
        else:
            from openai import OpenAI
            self.client = OpenAI(api_key=config.openai_api_key)

    def call(self, system: str, user: str) -> str:
        """Make a single judge LLM call with retry logic."""
        self.total_calls += 1

        for attempt in range(3):
            try:
                if self.config.judge_provider == "anthropic":
                    extra_kwargs = {}
                    if self.config.judge_model not in _TEMPERATURE_REJECTING_MODELS:
                        extra_kwargs["temperature"] = self.config.judge_temperature
                    response = self.client.messages.create(
                        model=self.config.judge_model,
                        max_tokens=self.config.judge_max_tokens,
                        system=system,
                        messages=[{"role": "user", "content": user}],
                        **extra_kwargs,
                    )
                    # Skip any ThinkingBlock ahead of the actual text answer (adaptive thinking).
                    text = next(b.text for b in response.content if b.type == "text")
                    self.total_tokens += (
                        response.usage.input_tokens + response.usage.output_tokens
                    )
                    return text
                else:
                    response = self.client.chat.completions.create(
                        model=self.config.judge_model,
                        temperature=self.config.judge_temperature,
                        max_tokens=self.config.judge_max_tokens,
                        messages=[
                            {"role": "system", "content": system},
                            {"role": "user", "content": user},
                        ],
                        response_format={"type": "json_object"},
                    )
                    text = response.choices[0].message.content
                    self.total_tokens += response.usage.total_tokens
                    return text
            except Exception as e:
                if attempt < 2:
                    wait = 15 * (attempt + 1)
                    print(f"  [RETRY] Judge call failed: {e}. Retrying in {wait}s...")
                    time.sleep(wait)
                else:
                    raise


def _extract_json(text: str) -> dict:
    """Extract JSON from LLM response, handling markdown code fences and truncation."""
    # Try direct parse first
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Try extracting from code fences
    match = re.search(r"```(?:json)?\s*\n?(.*?)\n?```", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass

    # Try finding first { to last }
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1:
        try:
            return json.loads(text[start : end + 1])
        except json.JSONDecodeError:
            pass

    # Handle truncated JSON — try to repair by closing open structures
    if start != -1:
        json_text = text[start:]
        # Remove trailing incomplete entries and close brackets
        json_text = _repair_truncated_json(json_text)
        try:
            return json.loads(json_text)
        except json.JSONDecodeError:
            pass

    raise ValueError(f"Could not extract JSON from judge response:\n{text[:500]}...")


def _repair_truncated_json(text: str) -> str:
    """Attempt to repair truncated JSON by closing open structures."""
    # Remove any trailing incomplete string or value
    # Find the last complete key-value pair or array element
    last_good = max(
        text.rfind("},"),
        text.rfind("}]"),
        text.rfind('"]'),
        text.rfind("]"),
    )
    if last_good == -1:
        last_good = text.rfind("}")

    if last_good == -1:
        return text

    text = text[: last_good + 1]

    # Count open/close brackets and add missing closers
    open_braces = text.count("{") - text.count("}")
    open_brackets = text.count("[") - text.count("]")

    text += "]" * max(open_brackets, 0)
    text += "}" * max(open_braces, 0)

    return text


def build_document_text(
    chunks: List[DocumentChunk],
    max_chunks: int = 200,
    max_chars_per_chunk: int = 2000,
    max_total_chars: int = 600000,
) -> str:
    """Format document chunks as text for the judge, sorted by priority.

    Enforces limits on per-chunk size and total text length to stay
    within the judge model's context window.
    """
    sorted_chunks = sorted(chunks, key=lambda c: (c.priority, c.source_file))
    limited = sorted_chunks[:max_chunks]

    parts = []
    total_chars = 0
    for chunk in limited:
        header = f"[{chunk.source_category.value}] {chunk.source_file}"
        if chunk.page_or_slide:
            header += f" (page {chunk.page_or_slide})"
        content = chunk.content[:max_chars_per_chunk]
        part = f"--- {header} ---\n{content}"
        if total_chars + len(part) > max_total_chars:
            break
        parts.append(part)
        total_chars += len(part)

    return "\n\n".join(parts)


def run_inventory_pass(
    judge: JudgeLLM,
    chunks: List[DocumentChunk],
    company_name: str,
    config: EvalConfig,
) -> InformationInventory:
    """Pass 1: Catalog all key facts in the source documents."""
    doc_text = build_document_text(chunks, max_chunks=config.inventory_max_chunks)

    user_prompt = INVENTORY_USER_PROMPT.format(
        company_name=company_name,
        documents_text=doc_text,
    )

    result_text = judge.call(INVENTORY_SYSTEM_PROMPT, user_prompt)
    data = _extract_json(result_text)

    # Normalize facts_by_section items to InformationInventoryItem-compatible dicts
    from eval.schemas import InformationInventoryItem
    normalized_facts = {}
    for section_name, items in data.get("facts_by_section", {}).items():
        normalized = []
        for item in items:
            if isinstance(item, dict):
                # Clean up page_or_slide — judge may return "page 3" instead of 3
                pos = item.get("page_or_slide")
                if isinstance(pos, str):
                    digits = re.sub(r"[^0-9]", "", pos)
                    item["page_or_slide"] = int(digits) if digits else None
                try:
                    normalized.append(InformationInventoryItem(**item))
                except Exception:
                    # Skip malformed items rather than crashing
                    continue
            else:
                normalized.append(item)
        normalized_facts[section_name] = normalized
    data["facts_by_section"] = normalized_facts

    return InformationInventory(**data)


def run_section_eval(
    judge: JudgeLLM,
    section_name: str,
    memo_section_data: dict,
    relevant_chunks: List[DocumentChunk],
    inventory: InformationInventory,
    source_conflicts: List[str],
    company_name: str,
    config: EvalConfig,
) -> SectionEvaluation:
    """Pass 2: Evaluate a single memo section on all 4 axes."""
    doc_text = build_document_text(
        relevant_chunks, max_chunks=config.section_eval_max_chunks
    )

    inventory_facts = inventory.facts_by_section.get(section_name, [])
    inventory_text = json.dumps(
        [item.model_dump() for item in inventory_facts], indent=2, default=str
    )

    system = SECTION_EVAL_SYSTEM_PROMPT.format(
        factual_accuracy_rubric=RUBRICS["factual_accuracy"],
        completeness_rubric=RUBRICS["completeness"],
        source_hierarchy_rubric=RUBRICS["source_hierarchy"],
        analytical_depth_rubric=RUBRICS["analytical_depth"],
    )

    user = SECTION_EVAL_USER_PROMPT.format(
        section_name=section_name,
        company_name=company_name,
        memo_section_json=json.dumps(memo_section_data, indent=2, default=str),
        source_documents_text=doc_text,
        inventory_for_section=inventory_text,
        source_conflicts=json.dumps(source_conflicts),
    )

    result_text = judge.call(system, user)
    data = _extract_json(result_text)

    # Normalize scores: ensure AxisScore objects have correct axis enum values
    from eval.schemas import AxisScore, EvalAxis
    if "scores" in data:
        for axis_name, score_data in data["scores"].items():
            if isinstance(score_data, dict):
                score_data["axis"] = axis_name
                data["scores"][axis_name] = AxisScore(**score_data)

    return SectionEvaluation(**data)


def run_synthesis_pass(
    judge: JudgeLLM,
    section_evals: List[SectionEvaluation],
    company_name: str,
) -> CrossSectionInsights:
    """Pass 3: Synthesize section evaluations into overall assessment."""
    evals_data = []
    for e in section_evals:
        d = e.model_dump()
        # Convert AxisScore objects in scores dict
        for axis_name, score in d.get("scores", {}).items():
            if hasattr(score, "model_dump"):
                d["scores"][axis_name] = score.model_dump()
        evals_data.append(d)

    evals_json = json.dumps(evals_data, indent=2, default=str)

    user = SYNTHESIS_USER_PROMPT.format(
        company_name=company_name,
        all_section_evaluations_json=evals_json,
    )

    result_text = judge.call(SYNTHESIS_SYSTEM_PROMPT, user)
    data = _extract_json(result_text)
    return CrossSectionInsights(**data)
