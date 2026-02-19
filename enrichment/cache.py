"""
File-based JSON cache with TTL for API responses.

Prevents redundant API calls during re-runs or testing.
"""

import json
import hashlib
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional


class EnrichmentCache:
    """Disk-based JSON cache with TTL for enrichment API responses."""

    def __init__(self, cache_dir: str = ".enrichment_cache", ttl_hours: int = 24):
        self.cache_dir = Path(cache_dir)
        self.ttl = timedelta(hours=ttl_hours)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self._hits = 0
        self._misses = 0

    def _make_key(self, provider: str, query: str) -> str:
        """Generate a cache key from provider name and query string."""
        raw = f"{provider}:{query}"
        return hashlib.sha256(raw.encode()).hexdigest()[:16]

    def _cache_path(self, key: str) -> Path:
        return self.cache_dir / f"{key}.json"

    def get(self, provider: str, query: str) -> Optional[dict]:
        """Retrieve cached result if it exists and is not expired."""
        key = self._make_key(provider, query)
        path = self._cache_path(key)

        if not path.exists():
            self._misses += 1
            return None

        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            cached_at = datetime.fromisoformat(data["cached_at"])
            if datetime.utcnow() - cached_at > self.ttl:
                path.unlink()  # Expired
                self._misses += 1
                return None
            self._hits += 1
            return data["result"]
        except (json.JSONDecodeError, KeyError, ValueError):
            path.unlink(missing_ok=True)
            self._misses += 1
            return None

    def set(self, provider: str, query: str, result: dict):
        """Store a result in the cache."""
        key = self._make_key(provider, query)
        path = self._cache_path(key)
        data = {
            "provider": provider,
            "query": query,
            "cached_at": datetime.utcnow().isoformat(),
            "result": result,
        }
        path.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")

    def clear(self):
        """Remove all cached entries."""
        for f in self.cache_dir.glob("*.json"):
            f.unlink()

    def stats(self) -> dict:
        """Return cache statistics."""
        files = list(self.cache_dir.glob("*.json"))
        return {
            "total_entries": len(files),
            "cache_dir": str(self.cache_dir),
            "ttl_hours": self.ttl.total_seconds() / 3600,
            "hits": self._hits,
            "misses": self._misses,
        }
