"""
USPTO PatentsView provider.

Uses the free PatentsView API for patent status checks,
claims, assignees, and competitor patent landscape.

API docs: https://search.patentsview.org/api/v1/
"""

import json
import requests
from typing import List, Optional

from enrichment.base_provider import BaseEnrichmentProvider
from enrichment.schemas import (
    EnrichmentTargets, EnrichedDataPoint, EnrichmentSource,
    ConfidenceLevel, PatentRecord, PatentLandscape,
)
from enrichment.config import EnrichmentConfig
from enrichment.cache import EnrichmentCache


class USPTOProvider(BaseEnrichmentProvider):
    """
    Uses PatentsView API for patent landscape analysis.

    Free API, requires API key (obtainable at patentsview.org).
    Rate limit: 45 requests/minute.
    """

    provider_name = "uspto_patentsview"
    BASE_URL = "https://search.patentsview.org/api/v1/patent"

    def __init__(self, config: EnrichmentConfig, cache: EnrichmentCache):
        super().__init__(config, cache)
        self.api_key = config.patentsview_api_key
        self.max_results = config.max_patents_per_query

    def is_available(self) -> bool:
        return self.config.uspto_enabled and self.api_key is not None

    def _search_patents(self, query: dict, fields: Optional[List[str]] = None) -> Optional[dict]:
        """Execute a PatentsView API query."""
        if fields is None:
            fields = [
                "patent_id", "patent_title", "patent_abstract",
                "patent_date", "patent_num_claims",
                "assignees.assignee_organization",
                "inventors.inventor_name_first",
                "inventors.inventor_name_last",
                "application.filing_date",
                "cpcs.cpc_group_id",
            ]

        params = {
            "q": json.dumps(query),
            "f": json.dumps(fields),
            "o": json.dumps({
                "per_page": self.max_results,
                "matched_subentities_only": True,
            }),
            "s": json.dumps([{"patent_date": "desc"}]),
        }

        headers = {"X-Api-Key": self.api_key}

        response = requests.get(
            self.BASE_URL,
            params=params,
            headers=headers,
            timeout=self.config.provider_timeout_seconds,
        )
        response.raise_for_status()
        return response.json()

    def _parse_patent(self, patent_data: dict) -> PatentRecord:
        """Parse a single patent from API response into PatentRecord."""
        inventors = []
        for inv in patent_data.get("inventors", []):
            first = inv.get("inventor_name_first", "")
            last = inv.get("inventor_name_last", "")
            full = f"{first} {last}".strip()
            if full:
                inventors.append(full)

        assignees = patent_data.get("assignees", [])
        assignee = assignees[0].get("assignee_organization") if assignees else None

        cpcs = [
            cpc.get("cpc_group_id", "")
            for cpc in patent_data.get("cpcs", [])
            if cpc.get("cpc_group_id")
        ]

        filing_date = None
        app = patent_data.get("application")
        if app:
            filing_date = app.get("filing_date")

        patent_id = patent_data.get("patent_id")

        return PatentRecord(
            patent_number=patent_id,
            title=patent_data.get("patent_title", "Unknown"),
            abstract=patent_data.get("patent_abstract"),
            filing_date=filing_date,
            grant_date=patent_data.get("patent_date"),
            status="granted",  # PatentsView only has granted patents
            assignee=assignee,
            inventors=inventors,
            claims_count=patent_data.get("patent_num_claims"),
            cpc_codes=cpcs,
            source_url=f"https://patents.google.com/patent/US{patent_id}" if patent_id else None,
        )

    def _search_by_assignee(self, company_name: str) -> List[PatentRecord]:
        """Search patents by assignee (company name)."""
        query = {
            "_contains": {
                "assignees.assignee_organization": company_name
            }
        }
        cache_key = f"assignee:{company_name}"
        result = self._cached_call(cache_key, self._search_patents, query)

        if result is None or "patents" not in result:
            return []

        return [self._parse_patent(p) for p in result["patents"]]

    def _search_by_keyword(self, keywords: str) -> List[PatentRecord]:
        """Search patents by title/abstract keywords."""
        query = {
            "_text_any": {
                "patent_title": keywords
            }
        }
        cache_key = f"keyword:{keywords[:80]}"
        result = self._cached_call(cache_key, self._search_patents, query)

        if result is None or "patents" not in result:
            return []

        return [self._parse_patent(p) for p in result["patents"]]

    def enrich(self, targets: EnrichmentTargets) -> List[EnrichedDataPoint]:
        """Search for patents related to the company and its technology."""
        company_patents = []
        competitor_patents = []

        # Search by company name
        try:
            company_patents = self._search_by_assignee(targets.company_name)
        except Exception as e:
            self.errors.append(f"Company patent search failed: {e}")

        # Search by technology keywords
        keyword_patents = []
        for kw in targets.technology_keywords[:3]:
            try:
                keyword_patents.extend(self._search_by_keyword(kw))
            except Exception as e:
                self.errors.append(f"Keyword patent search failed for '{kw}': {e}")

        # Search competitor patents
        for comp in targets.competitor_names[:3]:
            try:
                comp_results = self._search_by_assignee(comp)
                competitor_patents.extend(comp_results)
            except Exception as e:
                self.errors.append(f"Competitor patent search failed for '{comp}': {e}")

        # Build landscape object
        search_terms = [targets.company_name] + targets.technology_keywords[:3]
        landscape = PatentLandscape(
            source=EnrichmentSource.USPTO_PATENTSVIEW,
            confidence=ConfidenceLevel.HIGH,  # Government data
            search_query=", ".join(search_terms),
            company_patents=company_patents,
            competitor_patents=competitor_patents,
            total_patents_found=len(company_patents) + len(keyword_patents) + len(competitor_patents),
            raw_source_url="https://patentsview.org",
        )

        return [landscape]
