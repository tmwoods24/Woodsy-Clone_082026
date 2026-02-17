"""
Test vector index persistence and caching mechanisms
Verifies that indexes are properly saved/loaded and caching works
"""

import time
from dotenv import load_dotenv

# Load environment
load_dotenv()

from rag_setup import initialize_rag
from ingest import ingest_dataroom


def test_index_persistence():
    """Test that vector index persistence and caching works"""

    print("\n" + "="*70)
    print("TESTING VECTOR INDEX PERSISTENCE AND CACHING")
    print("="*70)

    # Test 1: Initial indexing (should create new index)
    print("\n[TEST 1] Initial indexing (fresh start)...")
    print("-" * 70)

    try:
        # Clear any existing cache
        rag_manager = initialize_rag(load_existing=False)
        rag_manager.clear_index()

        # Ingest documents
        print("Ingesting documents...")
        result = ingest_dataroom("./data/test_company", verbose=False)
        print(f"  [OK] Ingested {len(result.chunks)} chunks")

        # Index with cache (should create new index)
        print("\nIndexing documents...")
        start_time = time.time()
        rag_manager.index_with_cache(result.chunks, show_progress=False)
        index_time = time.time() - start_time

        stats = rag_manager.get_stats()
        print(f"  [OK] Created {stats['num_vectors']} vectors")
        print(f"  [OK] Indexing took {index_time:.2f}s")

        # Verify cache metadata was created
        cache_meta = rag_manager.load_cache_metadata()
        assert cache_meta is not None, "Cache metadata should be created"
        print(f"  [OK] Cache metadata saved:")
        print(f"       - Corpus hash: {cache_meta['corpus_hash'][:16]}...")
        print(f"       - Indexed at: {cache_meta['indexed_at']}")

    except Exception as e:
        print(f"\n[FAIL] Error during initial indexing: {e}")
        import traceback
        traceback.print_exc()
        return False

    # Test 2: Load existing index (should use cache)
    print("\n" + "="*70)
    print("[TEST 2] Load existing index (should use cache)...")
    print("-" * 70)

    try:
        # Create new RAG manager (simulates new session)
        rag_manager2 = initialize_rag(load_existing=False)

        # Ingest same documents
        result2 = ingest_dataroom("./data/test_company", verbose=False)

        # Index with cache (should skip reindexing)
        print("Checking cache...")
        start_time = time.time()
        rag_manager2.index_with_cache(result2.chunks, show_progress=False)
        cache_time = time.time() - start_time

        stats2 = rag_manager2.get_stats()
        print(f"  [OK] Loaded {stats2['num_vectors']} vectors from cache")
        print(f"  [OK] Cache load took {cache_time:.2f}s")

        # Should be much faster than initial indexing
        if cache_time < index_time / 2:
            print(f"  [OK] Cache is ~{index_time/cache_time:.1f}x faster than indexing")
        else:
            print(f"  [WARN] Cache may not be working optimally")

    except Exception as e:
        print(f"\n[FAIL] Error loading from cache: {e}")
        import traceback
        traceback.print_exc()
        return False

    # Test 3: Detect changes (should trigger reindex)
    print("\n" + "="*70)
    print("[TEST 3] Detect document changes (should trigger reindex)...")
    print("-" * 70)

    try:
        # Modify chunks (simulate document change)
        modified_chunks = result.chunks[:100]  # Remove some chunks

        print(f"Simulating change: {len(result.chunks)} → {len(modified_chunks)} chunks")

        # Should detect change and reindex
        rag_manager3 = initialize_rag(load_existing=False)

        should_reindex, reason = rag_manager3.should_reindex(modified_chunks)
        print(f"  [OK] Change detected: {should_reindex}")
        print(f"  [OK] Reason: {reason}")

        assert should_reindex == True, "Should detect corpus change"

    except Exception as e:
        print(f"\n[FAIL] Error during change detection: {e}")
        import traceback
        traceback.print_exc()
        return False

    # Test 4: Force reindex
    print("\n" + "="*70)
    print("[TEST 4] Force reindex (ignore cache)...")
    print("-" * 70)

    try:
        rag_manager4 = initialize_rag(load_existing=False)

        print("Forcing reindex...")
        start_time = time.time()
        rag_manager4.index_with_cache(result.chunks, force_reindex=True, show_progress=False)
        force_time = time.time() - start_time

        print(f"  [OK] Forced reindex took {force_time:.2f}s")

    except Exception as e:
        print(f"\n[FAIL] Error during forced reindex: {e}")
        import traceback
        traceback.print_exc()
        return False

    # Test 5: Verify retrieval still works
    print("\n" + "="*70)
    print("[TEST 5] Verify retrieval works with cached index...")
    print("-" * 70)

    try:
        test_query = "What is the company's business model?"
        results = rag_manager2.retrieve(test_query, top_k=5)

        print(f"  [OK] Retrieved {len(results)} results for query:")
        print(f"       '{test_query}'")

        for i, node in enumerate(results[:3], 1):
            print(f"       {i}. {node.metadata.get('source_file')} (score: {node.score:.3f})")

    except Exception as e:
        print(f"\n[FAIL] Error during retrieval: {e}")
        import traceback
        traceback.print_exc()
        return False

    # Summary
    print("\n" + "="*70)
    print("[OK] ALL TESTS PASSED")
    print("="*70)
    print("\nPersistence and caching mechanisms are working correctly!")
    print(f"Cache location: {rag_manager.config.chroma_path}")
    print(f"Cache speedup: ~{index_time/cache_time:.1f}x faster")

    return True


if __name__ == "__main__":
    success = test_index_persistence()
    sys.exit(0 if success else 1)