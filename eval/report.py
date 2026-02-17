"""Markdown report generation for evaluation results."""

from eval.schemas import EvaluationResult, EvalAxis


def _score_to_grade(score: float) -> str:
    """Convert a numeric score to a letter grade."""
    if score >= 4.5:
        return "A"
    elif score >= 4.0:
        return "A-"
    elif score >= 3.5:
        return "B+"
    elif score >= 3.0:
        return "B"
    elif score >= 2.5:
        return "B-"
    elif score >= 2.0:
        return "C"
    elif score >= 1.5:
        return "C-"
    else:
        return "D"


def _score_bar(score: int, max_score: int = 5) -> str:
    """Create a simple text bar for a score."""
    filled = "█" * score
    empty = "░" * (max_score - score)
    return f"{filled}{empty}"


def generate_markdown_report(result: EvaluationResult) -> str:
    """Generate a human-readable markdown evaluation report."""
    lines = []

    # Header
    lines.append(f"# Evaluation Report: {result.company_name}")
    lines.append("")
    lines.append(f"**Eval ID:** {result.eval_id}")
    lines.append(f"**Date:** {result.timestamp.strftime('%Y-%m-%d %H:%M')}")
    lines.append(f"**Judge Model:** {result.judge_model}")
    lines.append(f"**Generator Model:** {result.generator_model}")
    lines.append(f"**Memo:** {result.memo_path}")
    lines.append("")

    # Overall score
    grade = _score_to_grade(result.overall_score)
    lines.append(f"## Overall Score: {result.overall_score:.2f}/5.0 ({grade})")
    lines.append("")

    # Axis scores table
    lines.append("### Axis Scores")
    lines.append("")
    lines.append("| Axis | Score | Grade |")
    lines.append("|------|-------|-------|")
    axis_labels = {
        "factual_accuracy": "Factual Accuracy",
        "completeness": "Completeness",
        "source_hierarchy": "Source Hierarchy",
        "analytical_depth": "Analytical Depth",
    }
    for axis_key, label in axis_labels.items():
        score = result.axis_scores.get(axis_key, 0)
        lines.append(f"| {label} | {score:.2f} | {_score_to_grade(score)} |")
    lines.append("")

    # Section heatmap
    lines.append("### Section Heatmap")
    lines.append("")
    lines.append("| Section | Accuracy | Complete | Hierarchy | Depth | Avg |")
    lines.append("|---------|----------|----------|-----------|-------|-----|")
    for section_eval in result.section_evaluations:
        acc = section_eval.scores.get("factual_accuracy")
        comp = section_eval.scores.get("completeness")
        hier = section_eval.scores.get("source_hierarchy")
        depth = section_eval.scores.get("analytical_depth")
        avg = section_eval.section_average
        lines.append(
            f"| {section_eval.section_name} "
            f"| {acc.score if acc else '-'} "
            f"| {comp.score if comp else '-'} "
            f"| {hier.score if hier else '-'} "
            f"| {depth.score if depth else '-'} "
            f"| {avg:.1f} |"
        )
    lines.append("")

    # Cross-section insights
    lines.append("---")
    lines.append("")
    lines.append("## Top 5 Priority Improvements")
    lines.append("")
    for i, improvement in enumerate(
        result.cross_section.priority_improvements[:5], 1
    ):
        lines.append(f"{i}. {improvement}")
    lines.append("")

    if result.cross_section.prompt_suggestions:
        lines.append("### Prompt / RAG Suggestions")
        lines.append("")
        for suggestion in result.cross_section.prompt_suggestions:
            lines.append(f"- {suggestion}")
        lines.append("")

    # Systemic patterns
    if result.cross_section.systemic_strengths:
        lines.append("### Systemic Strengths")
        lines.append("")
        for s in result.cross_section.systemic_strengths:
            lines.append(f"- {s}")
        lines.append("")

    if result.cross_section.systemic_weaknesses:
        lines.append("### Systemic Weaknesses")
        lines.append("")
        for w in result.cross_section.systemic_weaknesses:
            lines.append(f"- {w}")
        lines.append("")

    # Per-section details
    lines.append("---")
    lines.append("")
    lines.append("## Per-Section Details")
    lines.append("")

    for section_eval in result.section_evaluations:
        avg = section_eval.section_average
        grade = _score_to_grade(avg)
        lines.append(
            f"### {section_eval.section_name} ({avg:.1f}/5.0, {grade})"
        )
        lines.append("")

        # Scores for each axis
        for axis_key in ["factual_accuracy", "completeness", "source_hierarchy", "analytical_depth"]:
            axis_score = section_eval.scores.get(axis_key)
            if not axis_score:
                continue
            label = axis_labels.get(axis_key, axis_key)
            bar = _score_bar(axis_score.score)
            lines.append(
                f"**{label}: {axis_score.score}/5** {bar}"
            )
            lines.append(f"> {axis_score.justification}")
            lines.append("")

            if axis_score.evidence:
                lines.append("Evidence:")
                for ev in axis_score.evidence:
                    lines.append(f"- {ev}")
                lines.append("")

            if axis_score.suggestions:
                lines.append("Suggestions:")
                for sug in axis_score.suggestions:
                    lines.append(f"- {sug}")
                lines.append("")

        # Issue lists
        issues = [
            ("Hallucinated Claims", section_eval.hallucinated_claims),
            ("Misattributed Citations", section_eval.misattributed_citations),
            ("Missing Information", section_eval.missing_information),
            ("Null Fields With Data Available", section_eval.null_fields_with_data),
            ("Unresolved Source Conflicts", section_eval.unresolved_conflicts),
            ("Hierarchy Violations", section_eval.hierarchy_violations),
            ("Surface-Only Fields", section_eval.surface_only_fields),
            ("Strong Analysis Examples", section_eval.strong_analysis_examples),
        ]

        has_issues = any(items for _, items in issues)
        if has_issues:
            lines.append("#### Detailed Findings")
            lines.append("")
            for label, items in issues:
                if items:
                    lines.append(f"**{label}:**")
                    for item in items:
                        lines.append(f"- {item}")
                    lines.append("")

        lines.append("---")
        lines.append("")

    # Information inventory summary
    lines.append("## Information Inventory Summary")
    lines.append("")
    total_facts = sum(
        len(facts) for facts in result.information_inventory.facts_by_section.values()
    )
    lines.append(
        f"Total facts cataloged from source documents: **{total_facts}**"
    )
    lines.append("")
    lines.append("| Section | Facts Found |")
    lines.append("|---------|-------------|")
    for section_name, facts in result.information_inventory.facts_by_section.items():
        lines.append(f"| {section_name} | {len(facts)} |")
    lines.append("")

    if result.information_inventory.source_conflicts:
        lines.append("### Source Conflicts Identified")
        lines.append("")
        for conflict in result.information_inventory.source_conflicts:
            lines.append(f"- {conflict}")
        lines.append("")

    # Footer
    lines.append("---")
    lines.append("")
    lines.append(
        f"*Evaluation completed in {result.total_duration_seconds:.0f}s "
        f"| {result.total_judge_calls} judge calls "
        f"| {result.total_judge_tokens:,} tokens*"
    )

    return "\n".join(lines)
