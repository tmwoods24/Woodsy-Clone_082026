"""
Configuration for the enrichment system.

Follows the same dataclass pattern as rag_config.py.
"""

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


@dataclass
class EnrichmentConfig:
    """Configuration for the enrichment system."""

    # Master switch
    enabled: bool = True

    # Per-provider switches
    gemini_search_enabled: bool = True
    linkedin_enabled: bool = True
    uspto_enabled: bool = True
    sec_edgar_enabled: bool = True

    # API keys (loaded from environment in __post_init__)
    gemini_api_key: Optional[str] = None
    rapidapi_key: Optional[str] = None
    patentsview_api_key: Optional[str] = None
    # SEC EDGAR needs no key — just a User-Agent header
    sec_edgar_user_agent: str = "VCDiligenceAgent/1.0 (diligence@example.com)"

    # Gemini settings
    gemini_model: str = "gemini-2.5-flash"
    gemini_max_queries_per_run: int = 10  # Cap total Gemini calls per enrichment run

    # Cache settings
    cache_enabled: bool = True
    cache_dir: str = ".enrichment_cache"
    cache_ttl_hours: int = 24

    # Timeouts
    provider_timeout_seconds: int = 30
    total_enrichment_timeout_seconds: int = 120

    # Patent search settings
    max_patents_per_query: int = 25

    # SEC EDGAR settings
    max_filings_per_company: int = 5

    # LinkedIn settings
    linkedin_max_posts: int = 20  # Max recent posts to fetch per founder

    def __post_init__(self):
        if self.gemini_api_key is None:
            self.gemini_api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if self.rapidapi_key is None:
            self.rapidapi_key = os.getenv("RAPIDAPI_KEY")
        if self.patentsview_api_key is None:
            self.patentsview_api_key = os.getenv("PATENTSVIEW_API_KEY")

    @property
    def cache_path(self) -> Path:
        return Path(self.cache_dir)

    def ensure_cache_dir(self):
        self.cache_path.mkdir(parents=True, exist_ok=True)


DEFAULT_ENRICHMENT_CONFIG = EnrichmentConfig()
