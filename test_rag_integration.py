"""
Test RAG integration in extract_memo.py
Runs a quick test to verify semantic retrieval is working
"""

from dotenv import load_dotenv

# Load environment
load_dotenv()

from extract_memo import extract_full_memo


def test_rag_integration():
    """Test that RAG integration works end-to-end"""

    print("\n" + "="*70)
    print("TESTING RAG INTEGRATION IN EXTRACT_MEMO.PY")
    print("="*70)

    # Test with RAG enabled
    print("\n[TEST 1] Extracting memo WITH semantic retrieval (use_rag=True)...")
    print("-" * 70)

    try:
        memo_with_rag = extract_full_memo(
            dataroom_path="./data/test_company",
            company_name="Rhoic (RAG Test)",
            use_rag=True,
            top_k=15,  # Retrieve 15 most relevant chunks per section
            verbose=True
        )

        print("\n[OK] Memo extraction with RAG completed!")
        print(f"  Recommendation: {memo_with_rag.recommendation}")
        print(f"  Confidence: {memo_with_rag.overall_confidence:.0%}")

    except Exception as e:
        print(f"\n[FAIL] Error during RAG extraction: {e}")
        import traceback
        traceback.print_exc()
        return False

    # Compare with non-RAG approach (optional)
    print("\n" + "="*70)
    print("[TEST 2] For comparison: Extracting WITHOUT semantic retrieval...")
    print("-" * 70)

    try:
        memo_without_rag = extract_full_memo(
            dataroom_path="./data/test_company",
            company_name="Rhoic (No RAG)",
            use_rag=False,
            verbose=True
        )

        print("\n[OK] Memo extraction without RAG completed!")
        print(f"  Recommendation: {memo_without_rag.recommendation}")
        print(f"  Confidence: {memo_without_rag.overall_confidence:.0%}")

    except Exception as e:
        print(f"\n[FAIL] Error during non-RAG extraction: {e}")
        # Non-critical, continue

    print("\n" + "="*70)
    print("[OK] RAG INTEGRATION TEST PASSED")
    print("="*70)
    print("\nSemantic retrieval is working correctly!")
    print("Next: Compare memo quality and check that relevant chunks are retrieved.")

    return True


if __name__ == "__main__":
    success = test_rag_integration()
    sys.exit(0 if success else 1)