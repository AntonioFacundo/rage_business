"""Idempotency middleware: skip re-execution when idempotency_key was already processed."""

from typing import Any, Callable
from rage_business_core.bases.middleware import Middleware
from rage_business_core.core_types.result import Result


class IdempotencyMiddleware(Middleware):
    """If command has idempotency_key and it was already processed, return cached result."""

    def __init__(self, store: Any) -> None:
        """store: CachePort or dict-like with get(key) and set(key, value)."""
        self._store = store

    def handle(self, command: Any, next_fn: Callable[[Any], Result]) -> Result:
        key = getattr(command, "idempotency_key", None)
        if not key:
            return next_fn(command)

        cached = self._store.get(key) if hasattr(self._store, "get") else None
        if cached is not None:
            return cached if isinstance(cached, Result) else Result.ok(cached)

        result = next_fn(command)
        if hasattr(self._store, "set"):
            self._store.set(key, result)
        elif hasattr(self._store, "__setitem__"):
            self._store[key] = result
        return result
