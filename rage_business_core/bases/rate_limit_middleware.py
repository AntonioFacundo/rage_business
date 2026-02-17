"""Rate limit middleware: sliding window per key (e.g. user_id)."""

import time
from collections import defaultdict
from typing import Any, Callable
from rage_business_core.bases.middleware import Middleware
from rage_business_core.core_types.result import Result


def _default_key_fn(command: Any) -> str:
    return getattr(command, "user_id", None) or "anonymous"


class RateLimitMiddleware(Middleware):
    """Sliding-window rate limit. Configurable max_calls per window_seconds per key (e.g. user_id)."""

    def __init__(
        self,
        max_calls: int = 60,
        window_seconds: float = 60.0,
        key_fn: Callable[[Any], str] = None,
    ) -> None:
        self._max_calls = max_calls
        self._window_seconds = window_seconds
        self._key_fn = key_fn or _default_key_fn
        self._timestamps = defaultdict(list)

    def handle(self, command: Any, next_fn: Callable[[Any], Result]) -> Result:
        key = self._key_fn(command)
        now = time.monotonic()
        self._timestamps[key] = [
            t for t in self._timestamps[key]
            if now - t < self._window_seconds
        ]
        if len(self._timestamps[key]) >= self._max_calls:
            return Result.err(
                "Rate limit exceeded: max %s per %ss" % (self._max_calls, self._window_seconds)
            )
        self._timestamps[key].append(now)
        return next_fn(command)
