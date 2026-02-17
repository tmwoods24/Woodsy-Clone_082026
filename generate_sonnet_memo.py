"""One-off script to generate a Rhoic memo with Claude Sonnet 4.5."""

from dotenv import load_dotenv
load_dotenv()

from extract_memo import extract_full_memo, format_memo_markdown, format_memo_docx
from pathlib import Path

memo = extract_full_memo(
    "data/test_company",
    "Rhoic",
    model="claude-sonnet-4-5-20250929",
    verbose=True,
)

out = Path("outputs/sonnet_test")
out.mkdir(parents=True, exist_ok=True)

with open(out / "rhoic_memo.json", "w") as f:
    f.write(memo.model_dump_json(indent=2))

with open(out / "rhoic_memo.md", "w") as f:
    f.write(format_memo_markdown(memo))

format_memo_docx(memo, str(out / "rhoic_memo.docx"))

print(f"\nOutputs saved to {out}")
