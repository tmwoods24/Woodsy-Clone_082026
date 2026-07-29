"""CLI entry point for memo evaluation."""

import json
import argparse
from pathlib import Path
from datetime import datetime

from dotenv import load_dotenv
load_dotenv()

from eval.config import EvalConfig
from eval.runner import evaluate_memo
from eval.report import generate_markdown_report


def main():
    parser = argparse.ArgumentParser(
        description="Evaluate a generated investment memo against source documents"
    )
    parser.add_argument("memo_path", help="Path to the generated memo JSON file")
    parser.add_argument("dataroom_path", help="Path to the company's data room folder")
    parser.add_argument("company_name", help="Name of the company")
    parser.add_argument(
        "--judge-provider",
        default="anthropic",
        choices=["anthropic", "openai"],
        help="LLM provider for the judge model (default: anthropic)",
    )
    parser.add_argument(
        "--judge-model",
        default=None,
        help="Judge model name (default: claude-sonnet-5 for anthropic, gpt-5.6-sol for openai)",
    )
    parser.add_argument(
        "--output-dir",
        default="eval_results",
        help="Directory to save evaluation results (default: eval_results)",
    )
    parser.add_argument(
        "--quiet", action="store_true", help="Suppress progress output"
    )
    parser.add_argument(
        "--compare",
        default=None,
        help="Path to a previous eval result JSON to compare against",
    )

    args = parser.parse_args()

    config = EvalConfig(
        judge_provider=args.judge_provider,
        output_dir=args.output_dir,
    )
    if args.judge_model:
        config.judge_model = args.judge_model
    elif args.judge_provider == "openai":
        config.judge_model = "gpt-5.6-sol"

    # Run evaluation
    result = evaluate_memo(
        memo_path=args.memo_path,
        dataroom_path=args.dataroom_path,
        company_name=args.company_name,
        config=config,
        verbose=not args.quiet,
    )

    # Save results
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    # Save JSON
    json_path = output_dir / f"eval_{result.eval_id}_{timestamp}.json"
    with open(json_path, "w") as f:
        f.write(result.model_dump_json(indent=2))
    print(f"\nResults saved to: {json_path}")

    # Save Markdown report
    md_path = output_dir / f"eval_{result.eval_id}_{timestamp}.md"
    report = generate_markdown_report(result)
    with open(md_path, "w") as f:
        f.write(report)
    print(f"Report saved to: {md_path}")

    # Compare if requested
    if args.compare:
        from eval.compare import compare_evaluations
        from eval.schemas import EvaluationResult as EvalResult

        with open(args.compare) as f:
            prev_data = json.load(f)
        prev = EvalResult(**prev_data)
        comparison = compare_evaluations(prev, result)
        comp_path = output_dir / f"comparison_{timestamp}.md"
        with open(comp_path, "w") as f:
            f.write(comparison)
        print(f"Comparison saved to: {comp_path}")


if __name__ == "__main__":
    main()
