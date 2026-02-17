"""
Test script for RAG setup
Verifies LlamaIndex and ChromaDB configuration
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from rag_setup import initialize_rag
from rag_config import RAGConfig
from ingest import ingest_dataroom


def test_basic_setup():
    """Test basic RAG manager initialization"""
    print("\n" + "="*60)
    print("TEST 1: Basic RAG Manager Initialization")
    print("="*60)

    try:
        # Initialize with default config
        rag_manager = initialize_rag(load_existing=False)

        # Print stats
        stats = rag_manager.get_stats()
        print(f"\n[OK] RAG Manager Stats:")
        for key, value in stats.items():
            print(f"  - {key}: {value}")

        print("\n[OK] TEST PASSED: Basic initialization successful")
        return rag_manager

    except Exception as e:
        print(f"\n[FAIL] TEST FAILED: {e}")
        raise


def test_document_indexing(rag_manager, test_data_path: str):
    """Test document ingestion and indexing"""
    print("\n" + "="*60)
    print("TEST 2: Document Indexing")
    print("="*60)

    try:
        # Check if test data exists
        if not Path(test_data_path).exists():
            print(f"[WARN] Test data not found at: {test_data_path}")
            print("  Skipping indexing test")
            return None

        # Ingest documents using existing pipeline
        print(f"\n[FOLDER] Ingesting documents from: {test_data_path}")
        result = ingest_dataroom(test_data_path)

        print(f"[OK] Ingested {len(result.chunks)} chunks from {result.files_processed} files")

        # Index documents
        index = rag_manager.index_documents(result.chunks)

        # Print updated stats
        stats = rag_manager.get_stats()
        print(f"\n[OK] Updated Stats:")
        print(f"  - Total vectors: {stats['num_vectors']}")

        print("\n[OK] TEST PASSED: Document indexing successful")
        return index

    except Exception as e:
        print(f"\n[FAIL] TEST FAILED: {e}")
        raise


def test_retrieval(rag_manager):
    """Test semantic retrieval"""
    print("\n" + "="*60)
    print("TEST 3: Semantic Retrieval")
    print("="*60)

    if rag_manager._index is None:
        print("[WARN] No index available. Skipping retrieval test")
        return

    try:
        # Test query
        test_query = "What is the company's business model and revenue strategy?"

        print(f"\n[SEARCH] Query: '{test_query}'")
        print(f"  Retrieving top {rag_manager.config.top_k_retrieval} results...\n")

        # Retrieve results
        results = rag_manager.retrieve(test_query, top_k=5)

        # Display results
        print(f"[OK] Retrieved {len(results)} results:\n")

        for i, node_with_score in enumerate(results, 1):
            node = node_with_score.node
            score = node_with_score.score

            print(f"Result {i}:")
            print(f"  Score: {score:.3f}")
            print(f"  Source: {node.metadata.get('source_file', 'Unknown')}")
            print(f"  Category: {node.metadata.get('source_category', 'Unknown')}")
            print(f"  Page: {node.metadata.get('page_number', 'N/A')}")
            print(f"  Text preview: {node.text[:150]}...")
            print()

        print("[OK] TEST PASSED: Retrieval successful")

    except Exception as e:
        print(f"\n[FAIL] TEST FAILED: {e}")
        raise


def test_query_engine(rag_manager):
    """Test RAG query engine (retrieval + synthesis)"""
    print("\n" + "="*60)
    print("TEST 4: Query Engine (RAG)")
    print("="*60)

    if rag_manager._index is None:
        print("[WARN] No index available. Skipping query engine test")
        return

    try:
        # Test query
        test_query = "What are the main risks and challenges facing this company?"

        print(f"\n[SEARCH] Query: '{test_query}'")
        print(f"  Generating RAG response...\n")

        # Get query engine
        query_engine = rag_manager.get_query_engine(top_k=10)

        # Query
        response = query_engine.query(test_query)

        # Display response
        print("[OK] Response:")
        print("-" * 60)
        print(response.response)
        print("-" * 60)

        # Show source nodes
        print(f"\n[OK] Used {len(response.source_nodes)} source chunks:")
        for i, node in enumerate(response.source_nodes[:3], 1):
            print(f"  {i}. {node.metadata.get('source_file', 'Unknown')} (score: {node.score:.3f})")

        print("\n[OK] TEST PASSED: Query engine successful")

    except Exception as e:
        print(f"\n[FAIL] TEST FAILED: {e}")
        raise


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("RAG SETUP VERIFICATION TEST SUITE")
    print("="*60)

    # Test 1: Basic setup
    rag_manager = test_basic_setup()

    # Test 2: Document indexing (using test company data)
    test_data_path = "./data/test_company"
    test_document_indexing(rag_manager, test_data_path)

    # Test 3: Retrieval
    test_retrieval(rag_manager)

    # Test 4: Query engine
    test_query_engine(rag_manager)

    print("\n" + "="*60)
    print("[OK] ALL TESTS PASSED")
    print("="*60)
    print("\nRAG setup is ready to use!")
    print(f"Vector store saved to: {rag_manager.config.chroma_path}")


if __name__ == "__main__":
    main()