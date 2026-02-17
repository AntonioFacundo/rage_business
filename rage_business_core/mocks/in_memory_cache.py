"""In-memory cache: mock for cache systems (Redis, Memcached, etc.).

Replace with: redis, pymemcache, etc.
"""

from typing import Dict, Any, Optional, TypeVar
from rage_business_core.core_types.result import Result

T = TypeVar("T")


class InMemoryCache:
    """In-memory cache for testing.

    Usage:
        cache = InMemoryCache()
        cache.set("user:1", {"name": "Alice"}, ttl_seconds=300)
        user = cache.get("user:1").unwrap()
        cache.delete("user:1")
    """

    def __init__(self) -> None:
        self._store: Dict[str, Any] = {}

    def get(self, key: str) -> Result:
        """Get value from cache. Returns Result[Optional[T], str]."""
        try:
            value = self._store.get(key)
            return Result.ok(value)
        except Exception as e:
            return Result.err(str(e))

    def set(self, key: str, value: Any, ttl_seconds: Optional[int] = None) -> Result:
        """Store value in cache. TTL is ignored in mock. Returns Result[bool, str]."""
        try:
            self._store[key] = value
            return Result.ok(True)
        except Exception as e:
            return Result.err(str(e))

    def delete(self, key: str) -> Result:
        """Delete key from cache. Returns Result[bool, str]."""
        try:
            if key in self._store:
                del self._store[key]
            return Result.ok(True)
        except Exception as e:
            return Result.err(str(e))

    def clear(self) -> Result:
        """Clear entire cache. Returns Result[bool, str]."""
        try:
            self._store.clear()
            return Result.ok(True)
        except Exception as e:
            return Result.err(str(e))

    def has(self, key: str) -> bool:
        """Check if key exists (for testing)."""
        return key in self._store

    def size(self) -> int:
        """Get cache size (for testing)."""
        return len(self._store)
