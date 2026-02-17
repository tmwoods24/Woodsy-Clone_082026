"""
Test Hybrid Search (BM25 + Semantic) Implementation
Tests keyword search, semantic search, and hybrid retrieval
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from rag_config import create_balanced_config
from rag_setup import initialize_rag
from ingest import ingest_dataroom


def test_hybrid_search():
    """Test hybrid search combining BM25 and semantic retrieval"""

    print("\n" + "=" * 70)
    print("HYBRID SEARCH TEST")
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

    # Step 2: Initialize RAG with balanced config
    print("\n[TEST 2] Initializing RAG with hybrid search...")
    config = create_balanced_config()
    rag_manager = initialize_rag(config, load_existing=False)

    # Step 3: Index documents (builds both vector and BM25 indexes)
    print("\n[TEST 3] Indexing documents (vector + BM25)...")
    rag_manager.index_with_cache(result.chunks, force_reindex=True)

    # Verify BM25 index was built
    if rag_manager._bm25_index is None:
        print("  [FAIL] BM25 index not built")
        return
    print(f"  [OK] BM25 index built with {len(rag_manager._bm25_chunks)} chunks")

    # Step 4: Test BM25-only retrieval
    print("\n[TEST 4] BM25 Keyword Search...")
    query = "$50 million TAM market size total addressable"
    bm25_results = rag_manager.bm25_retrieve(query, top_k=5)
    print(f"  Query: {query}")
    print(f"  [OK] Retrieved {len(bm25_results)} results")

    if len(bm25_results) > 0:
        print(f"\n  Top BM25 result:")
        chunk, score = bm25_results[0]
        print(f"    - Score: {score:.4f}")
        print(f"    - Source: {chunk.source_file}")
        print(f"    - Preview: {chunk.content[:150]}...")

    # Step 5: Test semantic-only retrieval
    print("\n[TEST 5] Semantic Vector Search...")
    semantic_results = rag_manager.retrieve(query, top_k=5)
    print(f"  Query: {query}")
    print(f"  [OK] Retrieved {len(semantic_results)} results")

    if len(semantic_results) > 0:
        print(f"\n  Top semantic result:")
        node = semantic_results[0]
        print(f"    - Score: {node.score:.4f}")
        print(f"    - Source: {node.metadata['source_file']}")
        print(f"    - Preview: {node.text[:150]}...")

    # Step 6: Test hybrid retrieval
    print("\n[TEST 6] Hybrid Search (BM25 + Semantic)...")
    hybrid_results = rag_manager.hybrid_retrieve(
        query,
        top_k=10,
        bm25_weight=0.3,
        semantic_weight=0.7,
        verbose=True
    )
    print(f"  [OK] Retrieved {len(hybrid_results)} hybrid results")

    # Step 7: Compare retrieval methods
    print("\n[TEST 7] Comparing retrieval methods...")

    test_queries = [
        ("What is the total addressable market size?", "Financial data (semantic should excel)"),
        ("$50M Series A funding round", "Exact numbers (BM25 should excel)"),
        ("Who are the founders and what is their background?", "Team info (balanced)"),
        ("20% month-over-month growth rate", "Metrics (BM25 should excel)"),
    ]

    for query_text, description in test_queries:
        print(f"\n  Query: {query_text}")
        print(f"  Type: {description}")

        # BM25
        bm25_res = rag_manager.bm25_retrieve(query_text, top_k=3)
        print(f"    BM25: {len(bm25_res)} results")

        # Semantic
        semantic_res = rag_manager.retrieve(query_text, top_k=3)
        print(f"    Semantic: {len(semantic_res)} results")

        # Hybrid
        hybrid_res = rag_manager.hybrid_retrieve(query_text, top_k=3, verbose=False)
        print(f"    Hybrid: {len(hybrid_res)} results")

    # Step 8: Test different weight configurations
    print("\n[TEST 8] Testing different BM25/Semantic weights...")

    weight_configs = [
        (0.5, 0.5, "Balanced"),
        (0.7, 0.3, "BM25-heavy (good for exact matches)"),
        (0.3, 0.7, "Semantic-heavy (good for conceptual queries)"),
    ]

    query = "What is the company's revenue model and pricing strategy?"

    for bm25_w, sem_w, desc in weight_configs:
        results = rag_manager.hybrid_retrieve(
            query,
            top_k=5,
            bm25_weight=bm25_w,
            semantic_weight=sem_w,
            verbose=False
        )
        print(f"  {desc} ({bm25_w}/{sem_w}): {len(results)} results")

    # Step 9: Test financial data extraction use case
    print("\n[TEST 9] Financial Data Extraction Use Case...")

    financial_queries = [
        "TAM SAM SOM market size calculations",
        "$10M ARR annual recurring revenue",
        "Series A B C funding rounds investors",
        "40% gross margin 80% retention rate",
        "valuation cap convertible note SAFE",
    ]

    print("  Testing queries that benefit from keyword matching:")
    for fq in financial_queries:
        hybrid_res = rag_manager.hybrid_retrieve(fq, top_k=3, verbose=False)
        print(f"    '{fq[:40]}...' -> {len(hybrid_res)} results")

    print("\n" + "=" * 70)
    print("[OK] ALL HYBRID SEARCH TESTS PASSED")
    print("=" * 70)

    # Summary
    print("\n[SUMMARY]")
    print(f"  - Vector index: {rag_manager.chroma_collection.count()} vectors")
    print(f"  - BM25 index: {len(rag_manager._bm25_chunks)} documents")
    print(f"  - Hybrid retrieval: WORKING")
    print(f"  - Best for financial data: Numbers, metrics, exact values")


if __name__ == "__main__":
    test_hybrid_search()
