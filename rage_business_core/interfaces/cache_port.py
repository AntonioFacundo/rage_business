"""Cache port. No implementation."""

from typing import Protocol, TypeVar, Optional
from rage_business_core.core_types.result import Result

T = TypeVar("T")


class CachePort(Protocol):
    """Contract for cache. Implementations in platform/adapters.

    Required methods:
        - get(key) -> Result[Optional[T], str]
        - set(key, value, ttl_seconds?) -> Result[bool, str]
        - delete(key) -> Result[bool, str]
        - clear() -> Result[bool, str]
    """

    def get(self, key: str) -> Result[Optional[T], str]:
        """Get value from cache."""
        raise NotImplementedError(f"{type(self).__name__} must implement get(key: str)")

    def set(self, key: str, value: T, ttl_seconds: Optional[int] = None) -> Result[bool, str]:
        """Store value in cache with optional TTL."""
        raise NotImplementedError(f"{type(self).__name__} must implement set(key, value, ttl_seconds)")

    def delete(self, key: str) -> Result[bool, str]:
        """Delete key from cache."""
        raise NotImplementedError(f"{type(self).__name__} must implement delete(key: str)")

    def clear(self) -> Result[bool, str]:
        """Clear entire cache."""
        raise NotImplementedError(f"{type(self).__name__} must implement clear()")
