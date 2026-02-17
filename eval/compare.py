"""Compare two evaluation runs to show deltas."""

from eval.schemas import EvaluationResult


def _delta_str(new: float, old: float) -> str:
    """Format a delta with arrow indicator."""
    diff = new - old
    if diff > 0:
        return f"+{diff:.2f} ↑"
    elif diff < 0:
        return f"{diff:.2f} ↓"
    else:
        return "0.00 →"


def compare_evaluations(
    previous: EvaluationResult, current: EvaluationResult
) -> str:
    """Generate a markdown comparison report between two evaluation runs."""
    lines = []

    lines.append(f"# Evaluation Comparison: {current.company_name}")
    lines.append("")
    lines.append(f"**Previous:** {previous.eval_id} ({previous.timestamp.strftime('%Y-%m-%d %H:%M')})")
    lines.append(f"**Current:** {current.eval_id} ({current.timestamp.strftime('%Y-%m-%d %H:%M')})")
    lines.append(f"**Previous Judge:** {previous.judge_model}")
    lines.append(f"**Current Judge:** {current.judge_model}")
    lines.append("")

    # Overall score delta
    delta = _delta_str(current.overall_score, previous.overall_score)
    lines.append(f"## Overall Score: {previous.overall_score:.2f} → {current.overall_score:.2f} ({delta})")
    lines.append("")

    # Axis score deltas
    lines.append("### Axis Score Changes")
    lines.append("")
    lines.append("| Axis | Previous | Current | Delta |")
    lines.append("|------|----------|---------|-------|")
    axis_labels = {
        "factual_accuracy": "Factual Accuracy",
        "completeness": "Completeness",
        "source_hierarchy": "Source Hierarchy",
        "analytical_depth": "Analytical Depth",
    }
    for axis_key, label in axis_labels.items():
        prev = previous.axis_scores.get(axis_key, 0)
        curr = current.axis_scores.get(axis_key, 0)
        delta = _delta_str(curr, prev)
        lines.append(f"| {label} | {prev:.2f} | {curr:.2f} | {delta} |")
    lines.append("")

    # Section score deltas
    lines.append("### Section Score Changes")
    lines.append("")
    lines.append("| Section | Previous | Current | Delta |")
    lines.append("|---------|----------|---------|-------|")

    all_sections = set(previous.section_scores.keys()) | set(current.section_scores.keys())
    for section in sorted(all_sections):
        prev = previous.section_scores.get(section, 0)
        curr = current.section_scores.get(section, 0)
        delta = _delta_str(curr, prev)
        lines.append(f"| {section} | {prev:.1f} | {curr:.1f} | {delta} |")
    lines.append("")

    # Highlight biggest improvements and regressions
    section_deltas = []
    for section in all_sections:
        prev = previous.section_scores.get(section, 0)
        curr = current.section_scores.get(section, 0)
        section_deltas.append((section, curr - prev))

    section_deltas.sort(key=lambda x: x[1], reverse=True)

    improvements = [(s, d) for s, d in section_deltas if d > 0]
    regressions = [(s, d) for s, d in section_deltas if d < 0]

    if improvements:
        lines.append("### Improvements")
        lines.append("")
        for section, delta in improvements:
            lines.append(f"- **{section}**: +{delta:.2f}")
        lines.append("")

    if regressions:
        lines.append("### Regressions")
        lines.append("")
        for section, delta in regressions:
            lines.append(f"- **{section}**: {delta:.2f}")
        lines.append("")

    # Compare priority improvements
    lines.append("### Priority Improvements Comparison")
    lines.append("")
    lines.append("**Previous run's top improvements:**")
    for i, imp in enumerate(previous.cross_section.priority_improvements[:5], 1):
        lines.append(f"{i}. {imp}")
    lines.append("")
    lines.append("**Current run's top improvements:**")
    for i, imp in enumerate(current.cross_section.priority_improvements[:5], 1):
        lines.append(f"{i}. {imp}")
    lines.append("")

    return "\n".join(lines)
