"""
Enrichment orchestrator.

Extracts enrichment targets from the Phase 1 memo,
runs all available providers in parallel, and aggregates results.
"""

import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Optional

from enrichment.config import EnrichmentConfig, DEFAULT_ENRICHMENT_CONFIG
from enrichment.cache import EnrichmentCache
from enrichment.schemas import (
    EnrichmentTargets, EnrichmentResults,
    FounderVerification, CompetitorFunding,
    CompanyNewsItem, PatentLandscape,
    SECFiling, MarketValidation,
)
from enrichment.base_provider import BaseEnrichmentProvider
from enrichment.gemini_provider import GeminiSearchProvider
from enrichment.uspto_provider import USPTOProvider
from enrichment.sec_provider import SECEdgarProvider


def extract_enrichment_targets(memo) -> EnrichmentTargets:
    """
    Extract enrichment targets from a Phase 1 InvestmentMemo.

    Reads structured data from the Pydantic model fields to identify
    specific names, keywords, and claims for targeted API lookups.
    """
    targets = EnrichmentTargets(company_name=memo.company_name)

    # 1. Founder names from management_team.founders
    if memo.management_team and memo.management_team.founders:
        for founder in memo.management_team.founders:
            name = founder.name
            if name and name not in ("[Data unavailable]", "[Section extraction failed - data unavailable]"):
                targets.founder_names.append(name)

    # 2. Competitor names from competitive_landscape.real_competitors
    if memo.competitive_landscape and memo.competitive_landscape.real_competitors:
        for comp in memo.competitive_landscape.real_competitors:
            name = comp.name
            if name and name not in ("[Data unavailable]", "[Section extraction failed - data unavailable]"):
                targets.competitor_names.append(name)

    # 3. Technology keywords for patent search
    if memo.product_technology:
        if memo.product_technology.technical_breakthrough:
            text = memo.product_technology.technical_breakthrough
            if text and "unavailable" not in text.lower():
                targets.technology_keywords.append(text[:100])
        for claim in (memo.product_technology.performance_claims or [])[:3]:
            if claim and "unavailable" not in claim.lower():
                targets.patent_keywords.append(claim[:80])

    # 4. IP-related keywords from moat section
    if memo.moat_defensibility and memo.moat_defensibility.ip_position:
        ip_text = memo.moat_defensibility.ip_position
        if ip_text and "unavailable" not in ip_text.lower():
            targets.patent_keywords.append(ip_text[:100])

    # 5. B2B customer/partner names for SEC lookups
    if memo.gtm_strategy and memo.gtm_strategy.strategic_partnerships:
        for partner in memo.gtm_strategy.strategic_partnerships:
            if partner and len(partner) >= 3 and "unavailable" not in partner.lower():
                targets.customer_names.append(partner)

    # 6. Market claims to validate
    if memo.market_opportunity and memo.market_opportunity.market_sizing:
        sizing = memo.market_opportunity.market_sizing
        if sizing.tam and "unavailable" not in sizing.tam.lower():
            targets.market_claims.append(f"TAM: {sizing.tam}")
        if sizing.sam and "unavailable" not in sizing.sam.lower():
            targets.market_claims.append(f"SAM: {sizing.sam}")

    return targets


class EnrichmentManager:
    """
    Orchestrates all enrichment providers.

    - Extracts targets from the memo
    - Runs providers in parallel via ThreadPoolExecutor
    - Aggregates results into EnrichmentResults
    - Handles graceful degradation (provider failures don't crash the pipeline)
    """

    def __init__(self, config: Optional[EnrichmentConfig] = None):
        self.config = config or DEFAULT_ENRICHMENT_CONFIG
        self.cache = EnrichmentCache(
            cache_dir=self.config.cache_dir,
            ttl_hours=self.config.cache_ttl_hours,
        )

        # Initialize available providers (each wrapped in try/except
        # so one provider failing doesn't block the others)
        self.providers: list[BaseEnrichmentProvider] = []
        self.init_errors: list[str] = []

        try:
            gemini = GeminiSearchProvider(self.config, self.cache)
            if gemini.is_available():
                self.providers.append(gemini)
        except Exception as e:
            self.init_errors.append(f"gemini_search init failed: {e}")

        try:
            uspto = USPTOProvider(self.config, self.cache)
            if uspto.is_available():
                self.providers.append(uspto)
        except Exception as e:
            self.init_errors.append(f"uspto init failed: {e}")

        try:
            sec = SECEdgarProvider(self.config, self.cache)
            if sec.is_available():
                self.providers.append(sec)
        except Exception as e:
            self.init_errors.append(f"sec_edgar init failed: {e}")

    def run(self, memo, verbose: bool = True) -> EnrichmentResults:
        """
        Run all enrichment providers against the Phase 1 memo.

        Args:
            memo: InvestmentMemo from Phase 1
            verbose: Print progress

        Returns:
            EnrichmentResults with all enriched data
        """
        start_time = time.time()

        # Step 1: Extract targets
        targets = extract_enrichment_targets(memo)

        if verbose:
            print(f"\n  [ENRICH] Targets extracted:")
            if targets.founder_names:
                print(f"    Founders: {', '.join(targets.founder_names)}")
            if targets.competitor_names:
                print(f"    Competitors: {', '.join(targets.competitor_names)}")
            if targets.technology_keywords:
                print(f"    Tech keywords: {', '.join(targets.technology_keywords[:3])}")
            if targets.customer_names:
                print(f"    Customers/Partners: {', '.join(targets.customer_names[:3])}")
            if targets.market_claims:
                print(f"    Market claims to validate: {len(targets.market_claims)}")
            print(f"    Available providers: {[p.provider_name for p in self.providers]}")
            if self.init_errors:
                for err in self.init_errors:
                    print(f"    [WARN] {err}")

        if not self.providers:
            if verbose:
                print(f"  [ENRICH] No providers available — skipping enrichment")
            results = EnrichmentResults(targets=targets)
            results.providers_failed = [err.split(" init")[0] for err in self.init_errors]
            return results

        # Step 2: Run providers in parallel
        results = EnrichmentResults(targets=targets)

        def _run_provider(provider: BaseEnrichmentProvider):
            provider_start = time.time()
            try:
                data_points = provider.enrich(targets)
                elapsed = time.time() - provider_start
                if verbose:
                    print(f"    [{provider.provider_name}] {len(data_points)} results in {elapsed:.1f}s")
                return provider.provider_name, data_points, provider.errors
            except Exception as e:
                elapsed = time.time() - provider_start
                if verbose:
                    print(f"    [{provider.provider_name}] FAILED in {elapsed:.1f}s: {e}")
                return provider.provider_name, [], [str(e)]

        with ThreadPoolExecutor(max_workers=len(self.providers)) as executor:
            futures = {
                executor.submit(_run_provider, p): p
                for p in self.providers
            }

            for future in as_completed(futures):
                provider_name, data_points, errors = future.result()
                results.providers_used.append(provider_name)

                if errors:
                    results.providers_failed.append(provider_name)

                # Route data points to the correct result fields
                for dp in data_points:
                    if isinstance(dp, FounderVerification):
                        results.founder_verifications.append(dp)
                    elif isinstance(dp, CompetitorFunding):
                        results.competitor_funding.append(dp)
                    elif isinstance(dp, CompanyNewsItem):
                        results.company_news.append(dp)
                    elif isinstance(dp, PatentLandscape):
                        results.patent_landscape = dp
                    elif isinstance(dp, SECFiling):
                        results.sec_filings.append(dp)
                    elif isinstance(dp, MarketValidation):
                        results.market_validations.append(dp)

        # Aggregate stats
        results.total_api_calls = sum(p.api_calls_made for p in self.providers)
        results.total_enrichment_time_seconds = time.time() - start_time

        if verbose:
            print(f"  [ENRICH] Complete: {results.total_api_calls} API calls in {results.total_enrichment_time_seconds:.1f}s")
            cache_stats = self.cache.stats()
            if cache_stats["hits"] > 0:
                print(f"  [ENRICH] Cache: {cache_stats['hits']} hits, {cache_stats['misses']} misses")

        return results
