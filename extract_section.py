"""
Phase 0 Proof of Concept: Extract a single memo section from a PDF

This script demonstrates the core extraction loop:
1. Parse PDF into chunks
2. Send chunks to LLM with structured output schema
3. Get back validated Pydantic model

Run this on a pitch deck to test the pipeline before building the full agent.
"""

import os
import json
from pathlib import Path
from typing import Optional

from openai import OpenAI
from pydantic import BaseModel, Field

# Local imports
from parsers.pdf import parse_pdf
from schemas import DocumentChunk, Citation


# =============================================================================
# EXTRACTION SCHEMAS (simplified for Phase 0)
# =============================================================================

class CompanyOverview(BaseModel):
    """Simplified company overview extraction - Phase 0 target."""

    company_name: str
    one_liner: str = Field(description="One sentence description of what the company does")
    sector: str = Field(description="Industry sector (e.g., 'B2B SaaS', 'Consumer Health')")
    stage: str = Field(description="Company stage (e.g., 'Pre-seed', 'Seed', 'Series A')")
    founded_year: Optional[int] = None
    location: Optional[str] = None
    website: Optional[str] = None
    problem_statement: str = Field(description="The problem the company is solving")
    solution: str = Field(description="How the company solves the problem")
    citations: list[Citation] = Field(default_factory=list)


# =============================================================================
# EXTRACTION LOGIC
# =============================================================================

EXTRACTION_PROMPT = """You are an expert VC analyst extracting structured information from a pitch deck.

Analyze the following document chunks from a pitch deck and extract company overview information.

IMPORTANT GUIDELINES:
1. Only extract information explicitly stated in the documents
2. If information is not present, use null/None
3. For each key fact, note which page it came from in the citations
4. Be precise with numbers and claims - do not infer or estimate

DOCUMENT CHUNKS:
{chunks}

Extract the company overview information and return it as structured JSON matching this schema:
- company_name: The company's name
- one_liner: One sentence description of what they do
- sector: Industry sector
- stage: Funding stage
- founded_year: Year founded (null if not stated)
- location: HQ location (null if not stated)
- website: Company website (null if not stated)
- problem_statement: The problem they're solving
- solution: Their solution to the problem
- citations: List of citations linking facts to source pages

Return ONLY valid JSON, no additional text."""


def extract_company_overview(
    chunks: list[DocumentChunk],
    model: str = "gpt-5.6-luna",
    verbose: bool = True
) -> CompanyOverview:
    """
    Extract company overview from document chunks using LLM.

    Args:
        chunks: List of DocumentChunk objects from a pitch deck
        model: OpenAI model to use
        verbose: Print progress info

    Returns:
        CompanyOverview Pydantic model
    """
    # Initialize OpenAI client (assumes OPENAI_API_KEY in environment)
    client = OpenAI()

    # Format chunks for the prompt
    formatted_chunks = []
    for chunk in chunks:
        formatted_chunks.append(
            f"[Page {chunk.page_or_slide}]\n{chunk.content}"
        )
    chunks_text = "\n\n---\n\n".join(formatted_chunks)

    # Truncate if too long (simple approach - could be smarter)
    max_chars = 15000
    if len(chunks_text) > max_chars:
        chunks_text = chunks_text[:max_chars] + "\n\n[TRUNCATED]"

    prompt = EXTRACTION_PROMPT.format(chunks=chunks_text)

    if verbose:
        print(f"Sending {len(chunks)} chunks to {model}...")

    # Call LLM with structured output
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a precise VC analyst. Extract only what is explicitly stated."},
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"},
        temperature=0.1  # Low temperature for factual extraction
    )

    # Parse response
    response_text = response.choices[0].message.content
    response_json = json.loads(response_text)

    if verbose:
        print(f"Tokens used: {response.usage.total_tokens}")

    # Validate with Pydantic
    overview = CompanyOverview(**response_json)

    return overview


def format_overview_report(overview: CompanyOverview) -> str:
    """Format the extracted overview as a readable report."""
    report = f"""
================================================================================
COMPANY OVERVIEW: {overview.company_name}
================================================================================

{overview.one_liner}

Sector: {overview.sector}
Stage: {overview.stage}
Founded: {overview.founded_year or 'Not specified'}
Location: {overview.location or 'Not specified'}
Website: {overview.website or 'Not specified'}

PROBLEM
-------
{overview.problem_statement}

SOLUTION
--------
{overview.solution}

CITATIONS
---------
"""
    for i, citation in enumerate(overview.citations, 1):
        report += f"{i}. Page {citation.page_or_slide}: \"{citation.quote}\"\n"

    if not overview.citations:
        report += "(No citations recorded)\n"

    return report


# =============================================================================
# MAIN
# =============================================================================

def main(pdf_path: str):
    """
    Main entry point for Phase 0 testing.

    Args:
        pdf_path: Path to a pitch deck PDF
    """
    print(f"\n{'='*60}")
    print("VC DILIGENCE AGENT - Phase 0 Proof of Concept")
    print(f"{'='*60}\n")

    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("ERROR: OPENAI_API_KEY not set in environment")
        print("Set it with: export OPENAI_API_KEY='your-key-here'")
        return

    # Step 1: Parse PDF
    print(f"Step 1: Parsing PDF: {pdf_path}")
    chunks = parse_pdf(pdf_path)
    print(f"        Extracted {len(chunks)} page chunks\n")

    # Step 2: Extract company overview
    print("Step 2: Extracting company overview...")
    overview = extract_company_overview(chunks)
    print("        Extraction complete!\n")

    # Step 3: Display results
    print("Step 3: Results")
    print(format_overview_report(overview))

    # Step 4: Save structured output
    output_path = Path(pdf_path).stem + "_overview.json"
    with open(output_path, "w") as f:
        f.write(overview.model_dump_json(indent=2))
    print(f"\nStructured output saved to: {output_path}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python extract_section.py <path_to_pitch_deck.pdf>")
        print("\nExample:")
        print("  python extract_section.py data/sample_dataroom/pitch_deck.pdf")
        sys.exit(1)

    main(sys.argv[1])
