"""Async cache port. No implementation."""

from typing import Protocol, TypeVar, Optional, Any
from rage_business_core.core_types.result import Result

T = TypeVar("T")


class AsyncCachePort(Protocol):
    """Async contract for cache. Implementations in platform/adapters.

    Required methods (all async):
        - get(key) -> Result[Optional[T], str]
        - set(key, value, ttl_seconds?) -> Result[bool, str]
        - delete(key) -> Result[bool, str]
        - clear() -> Result[bool, str]

    Replace with: aioredis, aiomemcache, etc.
    """

    async def get(self, key: str) -> Result[Optional[T], str]:
        raise NotImplementedError(f"{type(self).__name__} must implement async get(key)")

    async def set(self, key: str, value: Any, ttl_seconds: Optional[int] = None) -> Result[bool, str]:
        raise NotImplementedError(f"{type(self).__name__} must implement async set(key, value)")

    async def delete(self, key: str) -> Result[bool, str]:
        raise NotImplementedError(f"{type(self).__name__} must implement async delete(key)")

    async def clear(self) -> Result[bool, str]:
        raise NotImplementedError(f"{type(self).__name__} must implement async clear()")
