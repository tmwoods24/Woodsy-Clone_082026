"""
Gemini Search Grounding provider.

Uses Gemini API with Google Search Grounding for:
- Founder verification (LinkedIn profiles, background checks)
- Competitor funding data
- Recent company news
- Market claim validation
"""

import json
import re
from typing import List, Optional

from enrichment.base_provider import BaseEnrichmentProvider
from enrichment.schemas import (
    EnrichmentTargets, EnrichedDataPoint, EnrichmentSource,
    ConfidenceLevel, FounderVerification, CompetitorFunding,
    CompanyNewsItem, MarketValidation,
)
from enrichment.config import EnrichmentConfig
from enrichment.cache import EnrichmentCache


def _flatten_to_strings(items: list) -> list[str]:
    """Convert a list of mixed strings/dicts to flat strings.

    Gemini sometimes returns structured dicts (e.g., {"institution": "MIT", "degree": "CS"})
    instead of flat strings. This normalizes them.
    """
    out = []
    for item in items:
        if isinstance(item, str):
            out.append(item)
        elif isinstance(item, dict):
            # Join non-null values into a readable string
            parts = [str(v) for v in item.values() if v]
            out.append(" — ".join(parts) if parts else str(item))
        else:
            out.append(str(item))
    return out


class GeminiSearchProvider(BaseEnrichmentProvider):
    """
    Uses Gemini API with Google Search Grounding for founder verification,
    competitor funding, company news, and market claim validation.
    """

    provider_name = "gemini_search"

    def __init__(self, config: EnrichmentConfig, cache: EnrichmentCache):
        super().__init__(config, cache)
        self.client = None
        if config.gemini_api_key:
            from google import genai
            self.client = genai.Client(api_key=config.gemini_api_key)
        self.model = config.gemini_model
        self.max_queries = config.gemini_max_queries_per_run

    def is_available(self) -> bool:
        return self.config.gemini_search_enabled and self.client is not None

    def _search_grounded_query(self, prompt: str) -> Optional[dict]:
        """Execute a single Gemini query with Google Search grounding."""
        from google.genai import types as genai_types

        grounding_tool = genai_types.Tool(
            google_search=genai_types.GoogleSearch()
        )
        # Note: response_mime_type="application/json" is NOT compatible
        # with Google Search grounding. We parse JSON from text instead.
        config = genai_types.GenerateContentConfig(
            tools=[grounding_tool],
            temperature=0.1,
        )
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=config,
        )

        # Extract grounding metadata for source URLs
        source_urls = []
        if (response.candidates and
                response.candidates[0].grounding_metadata and
                response.candidates[0].grounding_metadata.grounding_chunks):
            for chunk in response.candidates[0].grounding_metadata.grounding_chunks:
                if hasattr(chunk, "web") and chunk.web:
                    source_urls.append(chunk.web.uri)

        # Parse JSON response
        text = response.text or ""
        try:
            result = json.loads(text)
        except json.JSONDecodeError:
            # Try to extract JSON from markdown fences or raw text
            match = re.search(r"\{.*\}", text, re.DOTALL)
            if match:
                try:
                    result = json.loads(match.group())
                except json.JSONDecodeError:
                    result = {"raw_text": text}
            else:
                result = {"raw_text": text}

        result["_source_urls"] = source_urls
        return result

    def _first_source_url(self, result: dict) -> Optional[str]:
        """Extract the first source URL from a grounded result."""
        urls = result.get("_source_urls", [])
        return urls[0] if urls else None

    # -------------------------------------------------------------------------
    # Query types
    # -------------------------------------------------------------------------

    def _verify_founder(self, name: str, company: str) -> Optional[FounderVerification]:
        """Verify a single founder's background."""
        prompt = f"""Search for "{name}" who is associated with the company "{company}".

Return a JSON object with these fields:
- linkedin_url: Their LinkedIn profile URL (or null)
- current_title: Their current job title
- current_company: Their current company
- education: List of educational institutions and degrees
- prior_companies: List of prior companies and roles
- notable_achievements: List of notable achievements, publications, or awards
- verification_notes: Any noteworthy findings or discrepancies

Return ONLY valid JSON. Use null for unknown fields."""

        cache_key = f"founder:{name}:{company}"
        result = self._cached_call(cache_key, self._search_grounded_query, prompt)

        if result is None:
            return None

        return FounderVerification(
            source=EnrichmentSource.GEMINI_SEARCH,
            confidence=ConfidenceLevel.MEDIUM,
            raw_source_url=self._first_source_url(result),
            founder_name=name,
            linkedin_url=result.get("linkedin_url"),
            current_title=result.get("current_title"),
            current_company=result.get("current_company"),
            education=_flatten_to_strings(result.get("education", []) or []),
            prior_companies=_flatten_to_strings(result.get("prior_companies", []) or []),
            notable_achievements=_flatten_to_strings(result.get("notable_achievements", []) or []),
            verification_summary=result.get("verification_notes"),
        )

    def _lookup_competitor_funding(self, name: str) -> Optional[CompetitorFunding]:
        """Look up competitor funding data."""
        prompt = f"""Search for the latest funding information about the company "{name}".

Return a JSON object with:
- total_funding: Total funding raised (e.g., "$50M") or null
- last_round_type: Type of last round (e.g., "Series B") or null
- last_round_amount: Amount of last round or null
- last_round_date: Date of last round or null
- key_investors: List of notable investors
- valuation: Estimated valuation if available or null
- employee_count: Approximate employee count or null
- headquarters: Company HQ location or null

Return ONLY valid JSON. Use null for unknown fields."""

        cache_key = f"competitor_funding:{name}"
        result = self._cached_call(cache_key, self._search_grounded_query, prompt)

        if result is None:
            return None

        return CompetitorFunding(
            source=EnrichmentSource.GEMINI_SEARCH,
            confidence=ConfidenceLevel.MEDIUM,
            raw_source_url=self._first_source_url(result),
            competitor_name=name,
            total_funding=result.get("total_funding"),
            last_round_type=result.get("last_round_type"),
            last_round_amount=result.get("last_round_amount"),
            last_round_date=result.get("last_round_date"),
            key_investors=_flatten_to_strings(result.get("key_investors", []) or []),
            valuation=result.get("valuation"),
            employee_count=str(result.get("employee_count", "")) if result.get("employee_count") else None,
            headquarters=result.get("headquarters"),
        )

    def _search_company_news(self, company: str) -> List[CompanyNewsItem]:
        """Search for recent news about the company."""
        prompt = f"""Search for recent news about "{company}" (startup/company).

Return a JSON object with a "news" array where each item has:
- headline: News headline
- summary: 1-2 sentence summary
- date: Approximate date (YYYY-MM-DD or month/year) or null
- url: Source URL if available or null
- relevance: Why this matters for investors evaluating the company

Limit to the 5 most relevant and recent items.
Return ONLY valid JSON."""

        cache_key = f"news:{company}"
        result = self._cached_call(cache_key, self._search_grounded_query, prompt)

        if result is None:
            return []

        items = []
        for item in result.get("news", []):
            if not isinstance(item, dict):
                continue
            items.append(CompanyNewsItem(
                source=EnrichmentSource.GEMINI_SEARCH,
                confidence=ConfidenceLevel.MEDIUM,
                headline=item.get("headline", ""),
                summary=item.get("summary", ""),
                date=item.get("date"),
                url=item.get("url"),
                relevance=item.get("relevance"),
                raw_source_url=item.get("url"),
            ))
        return items

    def _validate_market_claim(self, claim: str, company: str) -> Optional[MarketValidation]:
        """Validate a specific market claim from the memo."""
        prompt = f"""The company "{company}" makes this claim: "{claim}"

Search for independent data to validate or challenge this claim.

Return a JSON object with:
- topic: What aspect this covers (e.g., "market size", "growth rate")
- finding: What independent sources say (include specific numbers)
- supports_claim: true if data supports, false if contradicts, null if unclear
- source_details: Where this data comes from

Return ONLY valid JSON."""

        cache_key = f"market_validation:{company}:{claim[:100]}"
        result = self._cached_call(cache_key, self._search_grounded_query, prompt)

        if result is None:
            return None

        return MarketValidation(
            source=EnrichmentSource.GEMINI_SEARCH,
            confidence=ConfidenceLevel.MEDIUM,
            raw_source_url=self._first_source_url(result),
            topic=result.get("topic", "market validation"),
            finding=result.get("finding", ""),
            supports_memo=result.get("supports_claim"),
            memo_claim=claim,
        )

    # -------------------------------------------------------------------------
    # Main entry point
    # -------------------------------------------------------------------------

    def enrich(self, targets: EnrichmentTargets) -> List[EnrichedDataPoint]:
        """Run all Gemini-based enrichment queries within the query budget."""
        results: List[EnrichedDataPoint] = []
        queries_remaining = self.max_queries

        # 1. Founder verifications (highest priority)
        for name in targets.founder_names:
            if queries_remaining <= 0:
                break
            try:
                verification = self._verify_founder(name, targets.company_name)
                if verification:
                    results.append(verification)
                queries_remaining -= 1
            except Exception as e:
                self.errors.append(f"Founder verification failed for {name}: {e}")

        # 2. Competitor funding
        for name in targets.competitor_names:
            if queries_remaining <= 0:
                break
            try:
                funding = self._lookup_competitor_funding(name)
                if funding:
                    results.append(funding)
                queries_remaining -= 1
            except Exception as e:
                self.errors.append(f"Competitor funding lookup failed for {name}: {e}")

        # 3. Company news (1 query)
        if queries_remaining > 0:
            try:
                news = self._search_company_news(targets.company_name)
                results.extend(news)
                queries_remaining -= 1
            except Exception as e:
                self.errors.append(f"Company news search failed: {e}")

        # 4. Market claim validation (if budget remains, max 3)
        for claim in targets.market_claims[:3]:
            if queries_remaining <= 0:
                break
            try:
                validation = self._validate_market_claim(claim, targets.company_name)
                if validation:
                    results.append(validation)
                queries_remaining -= 1
            except Exception as e:
                self.errors.append(f"Market validation failed: {e}")

        return results
