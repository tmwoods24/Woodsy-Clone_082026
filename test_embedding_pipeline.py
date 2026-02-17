"""
Test embedding creation pipeline in ingest.py
Verifies that embeddings are created during ingestion
"""

from dotenv import load_dotenv

# Load environment
load_dotenv()

from ingest import ingest_dataroom


def test_embedding_pipeline():
    """Test that embedding creation works during ingestion"""

    print("\n" + "="*70)
    print("TESTING EMBEDDING CREATION IN INGEST.PY")
    print("="*70)

    # Test WITHOUT embeddings (baseline)
    print("\n[TEST 1] Ingestion WITHOUT embeddings (create_embeddings=False)...")
    print("-" * 70)

    try:
        result_no_embed = ingest_dataroom(
            folder_path="./data/test_company",
            create_embeddings=False,
            verbose=True
        )

        print(f"\n[OK] Ingested {len(result_no_embed.chunks)} chunks")
        print(f"  Embeddings created: {result_no_embed.embeddings_created}")

        # Verify no embeddings were created
        chunks_with_embeddings = sum(1 for c in result_no_embed.chunks if c.embedding is not None)
        assert chunks_with_embeddings == 0, f"Expected 0 embeddings, got {chunks_with_embeddings}"
        print(f"  [OK] Verified: No embeddings attached to chunks")

    except Exception as e:
        print(f"\n[FAIL] Error during ingestion without embeddings: {e}")
        import traceback
        traceback.print_exc()
        return False

    # Test WITH embeddings
    print("\n" + "="*70)
    print("[TEST 2] Ingestion WITH embeddings (create_embeddings=True)...")
    print("-" * 70)

    try:
        result_with_embed = ingest_dataroom(
            folder_path="./data/test_company",
            create_embeddings=True,
            embedding_model="text-embedding-3-small",
            embedding_batch_size=50,  # Smaller batches for testing
            verbose=True
        )

        print(f"\n[OK] Ingested {len(result_with_embed.chunks)} chunks")
        print(f"  Embeddings created: {result_with_embed.embeddings_created}")
        print(f"  Model used: {result_with_embed.embedding_model}")

        # Verify embeddings were created
        chunks_with_embeddings = sum(1 for c in result_with_embed.chunks if c.embedding is not None)
        print(f"  [OK] Chunks with embeddings: {chunks_with_embeddings}/{len(result_with_embed.chunks)}")

        # Verify embedding dimensions
        if chunks_with_embeddings > 0:
            sample_chunk = next(c for c in result_with_embed.chunks if c.embedding is not None)
            embedding_dim = len(sample_chunk.embedding)
            print(f"  [OK] Embedding dimension: {embedding_dim}")
            assert embedding_dim == 1536, f"Expected 1536 dimensions, got {embedding_dim}"

        assert chunks_with_embeddings > 0, "No embeddings were created"

    except Exception as e:
        print(f"\n[FAIL] Error during ingestion with embeddings: {e}")
        import traceback
        traceback.print_exc()
        return False

    # Compare results
    print("\n" + "="*70)
    print("[TEST 3] Comparison")
    print("-" * 70)

    print(f"Same number of chunks: {len(result_no_embed.chunks) == len(result_with_embed.chunks)}")
    print(f"Embeddings created: 0 vs {result_with_embed.embeddings_created}")

    print("\n" + "="*70)
    print("[OK] ALL TESTS PASSED")
    print("="*70)
    print("\nEmbedding pipeline is working correctly!")
    print("Chunks can now be ingested with pre-computed embeddings.")

    return True


if __name__ == "__main__":
    success = test_embedding_pipeline()
    sys.exit(0 if success else 1)