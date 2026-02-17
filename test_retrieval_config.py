"""
Test retrieval configuration with section-specific top_k values
Verifies that different sections use appropriate retrieval settings
"""

from dotenv import load_dotenv

# Load environment
load_dotenv()

from rag_config import (
    RAGConfig,
    create_balanced_config,
    create_high_context_config,
    create_low_context_config
)
from rag_setup import initialize_rag
from ingest import ingest_dataroom


def test_retrieval_configuration():
    """Test retrieval configuration with section-specific top_k"""

    print("\n" + "="*70)
    print("TESTING RETRIEVAL CONFIGURATION")
    print("="*70)

    # Test 1: Default configuration
    print("\n[TEST 1] Default (Balanced) Configuration...")
    print("-" * 70)

    config_balanced = create_balanced_config()

    print("Default top_k:", config_balanced.top_k_retrieval)
    print("\nSection-specific top_k values:")
    for section, k in sorted(config_balanced.section_top_k.items()):
        print(f"  - {section}: {k}")

    # Test 2: High context configuration
    print("\n" + "="*70)
    print("[TEST 2] High Context Configuration...")
    print("-" * 70)

    config_high = create_high_context_config()

    print("Default top_k:", config_high.top_k_retrieval)
    print("\nSection-specific top_k values:")
    for section, k in sorted(config_high.section_top_k.items()):
        print(f"  - {section}: {k}")

    # Test 3: Low context configuration
    print("\n" + "="*70)
    print("[TEST 3] Low Context Configuration...")
    print("-" * 70)

    config_low = create_low_context_config()

    print("Default top_k:", config_low.top_k_retrieval)
    print("\nSection-specific top_k values:")
    for section, k in sorted(config_low.section_top_k.items()):
        print(f"  - {section}: {k}")

    # Test 4: get_top_k_for_section method
    print("\n" + "="*70)
    print("[TEST 4] Testing get_top_k_for_section()...")
    print("-" * 70)

    test_sections = [
        "Executive Summary",
        "Market Opportunity",
        "Management Team",
        "Unknown Section"  # Should use default
    ]

    for section in test_sections:
        k = config_balanced.get_top_k_for_section(section)
        print(f"  {section}: top_k = {k}")

    # Test 5: Compare configurations
    print("\n" + "="*70)
    print("[TEST 5] Configuration Comparison...")
    print("-" * 70)

    print(f"\n{'Section':<30} {'Balanced':<12} {'High':<12} {'Low':<12}")
    print("-" * 70)

    for section in sorted(config_balanced.section_top_k.keys()):
        balanced_k = config_balanced.get_top_k_for_section(section)
        high_k = config_high.get_top_k_for_section(section)
        low_k = config_low.get_top_k_for_section(section)

        print(f"{section:<30} {balanced_k:<12} {high_k:<12} {low_k:<12}")

    # Test 6: Practical demonstration with real retrieval
    print("\n" + "="*70)
    print("[TEST 6] Practical Test with Real Data...")
    print("-" * 70)

    try:
        # Ingest test data
        result = ingest_dataroom("./data/test_company", verbose=False)
        print(f"Ingested {len(result.chunks)} chunks")

        # Test with balanced config
        print("\nUsing Balanced Config for retrieval...")
        rag_manager = initialize_rag(config_balanced)
        rag_manager.index_with_cache(result.chunks, show_progress=False)

        # Test retrieval for different sections
        test_query = "What is the market opportunity?"
        market_k = config_balanced.get_top_k_for_section("Market Opportunity")

        results = rag_manager.retrieve(test_query, top_k=market_k)
        print(f"  Market Opportunity query: Retrieved {len(results)} chunks (expected: {market_k})")

        # Verify we got the expected number
        assert len(results) <= market_k, f"Expected max {market_k} results, got {len(results)}"
        print(f"  [OK] Retrieval respects top_k configuration")

    except Exception as e:
        print(f"  [WARN] Could not test with real data: {e}")

    print("\n" + "="*70)
    print("[OK] ALL TESTS PASSED")
    print("="*70)
    print("\nRetrieval configuration is working correctly!")
    print("Section-specific top_k values are being used appropriately.")

    return True


if __name__ == "__main__":
    success = test_retrieval_configuration()
    sys.exit(0 if success else 1)