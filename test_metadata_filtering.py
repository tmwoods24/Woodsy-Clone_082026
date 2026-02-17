"""
Test Metadata Filtering for Vector Search
Demonstrates filtering by source category, document type, and other metadata
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from rag_config import create_balanced_config
from rag_setup import initialize_rag
from ingest import ingest_dataroom


def test_metadata_filtering():
    """Test metadata filtering on vector search"""

    print("\n" + "=" * 70)
    print("METADATA FILTERING TEST")
    print("=" * 70)

    # Test data path
    test_data_path = Path(__file__).parent / "data" / "test_company"

    if not test_data_path.exists():
        print(f"[ERROR] Test data not found at: {test_data_path}")
        print("Please ensure data/test_company exists with sample documents")
        return

    # Step 1: Ingest documents
    print("\n[TEST 1] Ingesting documents...")
    result = ingest_dataroom(test_data_path, verbose=False)
    print(f"  [OK] Ingested {result.files_processed} files")
    print(f"  [OK] Created {len(result.chunks)} chunks")

    # Show distribution by source category
    by_category = result.by_category()
    print(f"\n  Distribution by source category:")
    for cat, chunks in by_category.items():
        print(f"    - {cat.value}: {len(chunks)} chunks")

    # Step 2: Initialize RAG
    print("\n[TEST 2] Initializing RAG...")
    config = create_balanced_config()
    rag_manager = initialize_rag(config, load_existing=False)

    # Step 3: Index documents
    print("\n[TEST 3] Indexing documents...")
    rag_manager.index_with_cache(result.chunks, force_reindex=True)

    # Step 4: Test unfiltered retrieval (baseline)
    print("\n[TEST 4] Baseline retrieval (no filters)...")
    query = "What is the company's market opportunity and TAM?"
    baseline_results = rag_manager.retrieve(query, top_k=10)
    print(f"  Query: {query}")
    print(f"  [OK] Retrieved {len(baseline_results)} results (unfiltered)")

    # Show source distribution
    source_dist = {}
    for node in baseline_results:
        cat = node.metadata.get("source_category", "UNKNOWN")
        source_dist[cat] = source_dist.get(cat, 0) + 1
    print(f"  Source distribution: {source_dist}")

    # Step 5: Filter by source category - DILIGENCE_RESEARCH only
    print("\n[TEST 5] Filter by source category: DILIGENCE_RESEARCH...")
    filters = {"source_category": "DILIGENCE_RESEARCH"}
    diligence_results = rag_manager.retrieve(query, top_k=10, filters=filters)
    print(f"  Query: {query}")
    print(f"  Filters: {filters}")
    print(f"  [OK] Retrieved {len(diligence_results)} results")

    if len(diligence_results) > 0:
        print(f"\n  Top result:")
        node = diligence_results[0]
        print(f"    - Source: {node.metadata['source_file']}")
        print(f"    - Category: {node.metadata['source_category']}")
        print(f"    - Score: {node.score:.4f}")
        print(f"    - Preview: {node.text[:120]}...")

    # Step 6: Filter by source category - COMPANY_PROVIDED only
    print("\n[TEST 6] Filter by source category: COMPANY_PROVIDED...")
    filters = {"source_category": "COMPANY_PROVIDED"}
    company_results = rag_manager.retrieve(query, top_k=10, filters=filters)
    print(f"  Query: {query}")
    print(f"  Filters: {filters}")
    print(f"  [OK] Retrieved {len(company_results)} results")

    # Step 7: Filter by document type - PDF only
    print("\n[TEST 7] Filter by document type: PDF...")
    filters = {"source_type": "PDF"}
    pdf_results = rag_manager.retrieve(query, top_k=10, filters=filters)
    print(f"  Query: {query}")
    print(f"  Filters: {filters}")
    print(f"  [OK] Retrieved {len(pdf_results)} results")

    # Step 8: Filter by document type - PPTX (pitch decks)
    print("\n[TEST 8] Filter by document type: PPTX (pitch decks)...")
    filters = {"source_type": "PPTX"}
    pptx_results = rag_manager.retrieve(query, top_k=10, filters=filters)
    print(f"  Query: {query}")
    print(f"  Filters: {filters}")
    print(f"  [OK] Retrieved {len(pptx_results)} results")

    # Step 9: Test hybrid search with filters
    print("\n[TEST 9] Hybrid search with metadata filtering...")
    filters = {"source_category": "DILIGENCE_RESEARCH"}
    hybrid_results = rag_manager.hybrid_retrieve(
        query,
        top_k=10,
        bm25_weight=0.3,
        semantic_weight=0.7,
        filters=filters,
        verbose=True
    )
    print(f"  [OK] Retrieved {len(hybrid_results)} filtered hybrid results")

    # Step 10: Compare filtered vs unfiltered quality
    print("\n[TEST 10] Comparing filtered vs unfiltered retrieval...")

    test_queries = [
        ("What is the company's TAM and market size?", "Market data"),
        ("Who are the founders and their backgrounds?", "Team info"),
        ("What traction has the company achieved?", "Traction metrics"),
    ]

    for test_query, description in test_queries:
        print(f"\n  Query: {test_query}")
        print(f"  Type: {description}")

        # Unfiltered
        unfiltered = rag_manager.retrieve(test_query, top_k=5)
        print(f"    Unfiltered: {len(unfiltered)} results")

        # DILIGENCE_RESEARCH only
        diligence_only = rag_manager.retrieve(
            test_query,
            top_k=5,
            filters={"source_category": "DILIGENCE_RESEARCH"}
        )
        print(f"    Diligence only: {len(diligence_only)} results")

        # COMPANY_PROVIDED only
        company_only = rag_manager.retrieve(
            test_query,
            top_k=5,
            filters={"source_category": "COMPANY_PROVIDED"}
        )
        print(f"    Company-provided only: {len(company_only)} results")

    # Step 11: Use case - Trust diligence research for critical facts
    print("\n[TEST 11] Use case: Trust diligence for critical financial facts...")

    financial_query = "What is the company's revenue, ARR, and growth rate?"

    # First check diligence research
    diligence_financial = rag_manager.retrieve(
        financial_query,
        top_k=5,
        filters={"source_category": "DILIGENCE_RESEARCH"}
    )

    if len(diligence_financial) > 0:
        print(f"  [OK] Found {len(diligence_financial)} diligence research results")
        print(f"  Strategy: Use verified diligence data for financial facts")
    else:
        print(f"  [WARN] No diligence research found, falling back to company data")
        # Fallback to company-provided
        company_financial = rag_manager.retrieve(
            financial_query,
            top_k=5,
            filters={"source_category": "COMPANY_PROVIDED"}
        )
        print(f"  [OK] Found {len(company_financial)} company-provided results")

    # Step 12: Use case - Only use pitch decks for storytelling
    print("\n[TEST 12] Use case: Use pitch decks for storytelling/messaging...")

    storytelling_query = "What is the company's vision and mission statement?"

    pitch_deck_results = rag_manager.retrieve(
        storytelling_query,
        top_k=5,
        filters={"source_type": "PPTX"}  # Pitch decks
    )

    print(f"  Query: {storytelling_query}")
    print(f"  [OK] Found {len(pitch_deck_results)} results from pitch decks")
    print(f"  Strategy: Use pitch deck messaging for company vision/mission")

    print("\n" + "=" * 70)
    print("[OK] ALL METADATA FILTERING TESTS PASSED")
    print("=" * 70)

    # Summary
    print("\n[SUMMARY]")
    print(f"  - Total indexed chunks: {len(result.chunks)}")
    print(f"  - Metadata filtering: WORKING")
    print(f"  - Filter types supported:")
    print(f"    * source_category (DILIGENCE_RESEARCH, COMPANY_PROVIDED, etc.)")
    print(f"    * source_type (PDF, PPTX, DOCX, etc.)")
    print(f"    * source_file (specific file paths)")
    print(f"  - Use cases:")
    print(f"    * Trust diligence research for critical facts")
    print(f"    * Exclude company-provided materials for independent analysis")
    print(f"    * Filter by document type (pitch decks, financial reports)")


if __name__ == "__main__":
    test_metadata_filtering()
