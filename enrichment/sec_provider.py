"""
SEC EDGAR provider.

Uses the free SEC EDGAR APIs for:
- Public company lookups (B2B customer validation)
- Company filing searches
- Confirming that named B2B customers/partners are real public companies

No API key required — only a User-Agent header.
Rate limit: 10 requests/second.
"""

import requests
import time
from typing import List, Optional

from enrichment.base_provider import BaseEnrichmentProvider
from enrichment.schemas import (
    EnrichmentTargets, EnrichedDataPoint, EnrichmentSource,
    ConfidenceLevel, SECFiling,
)
from enrichment.config import EnrichmentConfig
from enrichment.cache import EnrichmentCache


class SECEdgarProvider(BaseEnrichmentProvider):
    """
    Uses free SEC EDGAR APIs for B2B customer validation.

    Looks up named companies from the memo's traction and GTM sections
    to verify they are real public companies.
    """

    provider_name = "sec_edgar"
    COMPANY_TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"
    SUBMISSIONS_URL = "https://data.sec.gov/submissions/CIK{cik}.json"

    def __init__(self, config: EnrichmentConfig, cache: EnrichmentCache):
        super().__init__(config, cache)
        self.user_agent = config.sec_edgar_user_agent
        self.max_filings = config.max_filings_per_company
        self._tickers_cache = None

    def is_available(self) -> bool:
        return self.config.sec_edgar_enabled

    def _get_headers(self) -> dict:
        return {
            "User-Agent": self.user_agent,
            "Accept-Encoding": "gzip, deflate",
        }

    def _load_tickers(self) -> dict:
        """Load the company tickers file (cached in memory for the session)."""
        if self._tickers_cache is not None:
            return self._tickers_cache

        cache_key = "company_tickers"
        cached = self.cache.get(self.provider_name, cache_key)
        if cached is not None:
            self._tickers_cache = cached
            return cached

        response = requests.get(
            self.COMPANY_TICKERS_URL,
            headers=self._get_headers(),
            timeout=self.config.provider_timeout_seconds,
        )
        response.raise_for_status()
        tickers = response.json()
        self.api_calls_made += 1

        if self.config.cache_enabled:
            self.cache.set(self.provider_name, cache_key, tickers)
        self._tickers_cache = tickers
        return tickers

    def _lookup_by_name(self, company_name: str) -> Optional[dict]:
        """Look up company CIK and ticker by name."""
        try:
            tickers = self._load_tickers()
        except Exception as e:
            self.errors.append(f"Failed to load SEC tickers: {e}")
            return None

        name_lower = company_name.lower()
        for entry in tickers.values():
            title = entry.get("title", "")
            if name_lower in title.lower():
                cik = str(entry["cik_str"]).zfill(10)
                return {
                    "cik": cik,
                    "title": title,
                    "ticker": entry.get("ticker"),
                }
        return None

    def _get_submissions(self, cik: str) -> Optional[dict]:
        """Get filing submissions for a CIK."""
        cache_key = f"submissions:{cik}"

        def _do_fetch():
            # Respect SEC rate limits
            time.sleep(0.15)
            response = requests.get(
                self.SUBMISSIONS_URL.format(cik=cik),
                headers=self._get_headers(),
                timeout=self.config.provider_timeout_seconds,
            )
            response.raise_for_status()
            return response.json()

        return self._cached_call(cache_key, _do_fetch)

    def _lookup_company(self, company_name: str) -> List[SECFiling]:
        """Look up a single company in EDGAR and return filing records."""
        match = self._lookup_by_name(company_name)
        if match is None:
            return []

        cik = match["cik"]
        submissions = self._get_submissions(cik)
        if submissions is None:
            return []

        filings = []
        recent = submissions.get("filings", {}).get("recent", {})
        forms = recent.get("form", [])
        dates = recent.get("filingDate", [])

        count = 0
        for i, form in enumerate(forms):
            if form in ("10-K", "10-Q") and count < self.max_filings:
                filings.append(SECFiling(
                    source=EnrichmentSource.SEC_EDGAR,
                    confidence=ConfidenceLevel.HIGH,
                    company_name=match.get("title", company_name),
                    cik=cik,
                    ticker=match.get("ticker"),
                    filing_type=form,
                    filing_date=dates[i] if i < len(dates) else None,
                    raw_source_url=f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={cik}",
                ))
                count += 1

        return filings

    def enrich(self, targets: EnrichmentTargets) -> List[EnrichedDataPoint]:
        """Look up SEC filings for B2B customers/partners mentioned in the memo."""
        results: List[EnrichedDataPoint] = []

        for customer_name in targets.customer_names:
            if not customer_name or len(customer_name) < 3:
                continue
            try:
                filings = self._lookup_company(customer_name)
                results.extend(filings)
            except Exception as e:
                self.errors.append(f"SEC lookup failed for '{customer_name}': {e}")

        return results
