"""
Abstract base class for all enrichment providers.

Each provider:
1. Takes enrichment targets extracted from the Phase 1 memo
2. Makes API calls (with caching)
3. Returns structured EnrichedDataPoint objects
4. Handles errors gracefully (never crashes the pipeline)
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from enrichment.schemas import EnrichmentTargets, EnrichedDataPoint
from enrichment.cache import EnrichmentCache
from enrichment.config import EnrichmentConfig


class BaseEnrichmentProvider(ABC):
    """Abstract base class for enrichment providers."""

    provider_name: str = "base"

    def __init__(self, config: EnrichmentConfig, cache: EnrichmentCache):
        self.config = config
        self.cache = cache
        self.api_calls_made = 0
        self.errors: List[str] = []

    @abstractmethod
    def is_available(self) -> bool:
        """Check if this provider is enabled and has required credentials."""
        ...

    @abstractmethod
    def enrich(self, targets: EnrichmentTargets) -> List[EnrichedDataPoint]:
        """
        Run enrichment for the given targets.

        Returns a list of EnrichedDataPoint subclass instances.
        Must handle all exceptions internally and return partial
        results if some queries fail.
        """
        ...

    def _cached_call(self, query: str, api_func, *args, **kwargs) -> Optional[dict]:
        """
        Execute an API call with cache-through logic.

        Checks cache first, calls API on miss, stores result.
        """
        if self.config.cache_enabled:
            cached = self.cache.get(self.provider_name, query)
            if cached is not None:
                return cached

        try:
            result = api_func(*args, **kwargs)
            self.api_calls_made += 1
            if result is not None and self.config.cache_enabled:
                self.cache.set(self.provider_name, query, result)
            return result
        except Exception as e:
            self.errors.append(f"{self.provider_name}: {query} -> {str(e)}")
            return None
