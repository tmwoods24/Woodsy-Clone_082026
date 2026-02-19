"""
Real-Time Data Enrichment for VC Diligence Agent.

Modular enrichment system that queries external APIs after Phase 1 extraction
to validate, augment, and challenge memo claims before synthesis.
"""

from enrichment.config import EnrichmentConfig
from enrichment.cache import EnrichmentCache
from enrichment.manager import EnrichmentManager
from enrichment.schemas import EnrichmentTargets, EnrichmentResults

__all__ = [
    "EnrichmentConfig",
    "EnrichmentCache",
    "EnrichmentManager",
    "EnrichmentTargets",
    "EnrichmentResults",
]
