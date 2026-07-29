"""Orchestrates a full evaluation run."""

import json
import time
import uuid
from pathlib import Path
from typing import Optional

from eval.config import EvalConfig
from eval.schemas import EvaluationResult, EvalAxis
from eval.judge import (
    JudgeLLM,
    run_inventory_pass,
    run_section_eval,
    run_synthesis_pass,
)

from schemas import InvestmentMemo
from ingest import ingest_dataroom
from rag_setup import initialize_rag
from extract_memo import (
    SECTION_QUERY_EXPANSIONS,
    SECTION_QUERIES,
    retrieve_with_query_expansion,
)


# Section field name -> display name (mirrors extract_memo.py section_configs)
SECTION_FIELD_MAP = {
    "executive_summary": "Executive Summary",
    "management_team": "Management Team",
    "market_opportunity": "Market Opportunity",
    "business_model": "Business Model",
    "product_technology": "Product & Technology",
    "gtm_strategy": "Go-To-Market Strategy",
    "traction_momentum": "Traction & Momentum",
    "competitive_landscape": "Competitive Landscape",
    "moat_defensibility": "Moat & Defensibility",
    "risks_open_questions": "Risks & Open Questions",
}


def evaluate_memo(
    memo_path: str,
    dataroom_path: str,
    company_name: str,
    config: Optional[EvalConfig] = None,
    verbose: bool = True,
) -> EvaluationResult:
    """
    Run a full evaluation of a generated memo against its source documents.

    Args:
        memo_path: Path to the generated memo JSON file
        dataroom_path: Path to the company's data room folder
        company_name: Name of the company
        config: Evaluation configuration (uses defaults if None)
        verbose: Print progress

    Returns:
        Complete EvaluationResult object
    """
    if config is None:
        config = EvalConfig()

    start_time = time.time()
    eval_id = uuid.uuid4().hex[:12]

    # Load the memo
    with open(memo_path, "r") as f:
        memo_data = json.load(f)
    memo = InvestmentMemo(**memo_data)

    if verbose:
        print(f"\n{'='*60}")
        print(f"Evaluating memo for: {company_name}")
        print(f"Eval ID: {eval_id}")
        print(f"Judge model: {config.judge_provider}/{config.judge_model}")
        print(f"{'='*60}\n")

    # Initialize judge
    judge = JudgeLLM(config)

    # Ingest documents (same pipeline as memo generation)
    if verbose:
        print("Step 1: Ingesting source documents...")
    ingestion_result = ingest_dataroom(dataroom_path, verbose=False)
    all_chunks = ingestion_result.chunks

    if verbose:
        unique_files = len(set(c.source_file for c in all_chunks))
        print(f"  {len(all_chunks)} chunks from {unique_files} documents")

    # Pass 1: Information Inventory
    if verbose:
        print("\nStep 2: Building information inventory (Pass 1)...")
    inventory = run_inventory_pass(judge, all_chunks, company_name, config)
    if verbose:
        total_facts = sum(
            len(facts) for facts in inventory.facts_by_section.values()
        )
        print(f"  Cataloged {total_facts} facts across {len(inventory.facts_by_section)} sections")
        print(f"  Found {len(inventory.source_conflicts)} source conflicts")

    # Initialize RAG for retrieval
    if verbose:
        print("\nStep 3: Initializing RAG for section-level retrieval...")
    rag_manager = initialize_rag(load_existing=False)
    rag_manager.index_with_cache(all_chunks, show_progress=False)

    # Pass 2: Per-Section Evaluation
    section_evals = []
    for field_name, display_name in SECTION_FIELD_MAP.items():
        if verbose:
            section_num = len(section_evals) + 1
            print(f"\nStep 4.{section_num}: Evaluating {display_name}...")

        # Get memo section data
        section_data = memo_data.get(field_name, {})

        # Retrieve chunks with expanded coverage (2x what generator saw)
        base_top_k = rag_manager.config.get_top_k_for_section(display_name)
        eval_top_k = int(base_top_k * config.section_eval_retrieval_multiplier)
        num_queries = len(
            SECTION_QUERY_EXPANSIONS.get(
                display_name, [SECTION_QUERIES.get(display_name, "")]
            )
        )
        top_k_per_query = max(eval_top_k // max(num_queries, 1), 8)

        relevant_chunks = retrieve_with_query_expansion(
            rag_manager=rag_manager,
            section_name=display_name,
            top_k_per_query=top_k_per_query,
            use_expansion=True,
            verbose=False,
        )

        section_eval = run_section_eval(
            judge=judge,
            section_name=display_name,
            memo_section_data=section_data,
            relevant_chunks=relevant_chunks,
            inventory=inventory,
            source_conflicts=inventory.source_conflicts,
            company_name=company_name,
            config=config,
        )
        section_evals.append(section_eval)

        if verbose:
            avg = section_eval.section_average
            print(f"  Average: {avg:.1f}/5.0")
            for axis_name, axis_score in section_eval.scores.items():
                print(f"    {axis_name}: {axis_score.score}/5")

    # Pass 3: Cross-Section Synthesis
    if verbose:
        print(f"\nStep 5: Synthesizing overall assessment (Pass 3)...")
    cross_section = run_synthesis_pass(judge, section_evals, company_name)

    # Compute aggregate scores
    axis_scores = {}
    for axis in EvalAxis:
        scores = [
            e.scores[axis.value].score
            for e in section_evals
            if axis.value in e.scores
        ]
        axis_scores[axis.value] = sum(scores) / len(scores) if scores else 0.0

    section_scores = {e.section_name: e.section_average for e in section_evals}

    overall = sum(axis_scores.values()) / len(axis_scores) if axis_scores else 0.0

    duration = time.time() - start_time

    result = EvaluationResult(
        eval_id=eval_id,
        company_name=company_name,
        memo_path=memo_path,
        dataroom_path=dataroom_path,
        judge_model=f"{config.judge_provider}/{config.judge_model}",
        generator_model="openai/gpt-5.6-sol",
        information_inventory=inventory,
        section_evaluations=section_evals,
        cross_section=cross_section,
        overall_score=overall,
        axis_scores=axis_scores,
        section_scores=section_scores,
        total_duration_seconds=duration,
        total_judge_calls=judge.total_calls,
        total_judge_tokens=judge.total_tokens,
    )

    if verbose:
        print(f"\n{'='*60}")
        print(f"EVALUATION COMPLETE")
        print(f"{'='*60}")
        print(f"Overall Score: {overall:.2f}/5.0")
        print(f"  Factual Accuracy:  {axis_scores.get('factual_accuracy', 0):.2f}")
        print(f"  Completeness:      {axis_scores.get('completeness', 0):.2f}")
        print(f"  Source Hierarchy:   {axis_scores.get('source_hierarchy', 0):.2f}")
        print(f"  Analytical Depth:  {axis_scores.get('analytical_depth', 0):.2f}")
        print(
            f"\nDuration: {duration:.0f}s | "
            f"LLM calls: {judge.total_calls} | "
            f"Tokens: {judge.total_tokens:,}"
        )

    return result
