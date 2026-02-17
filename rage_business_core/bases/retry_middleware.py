"""Retry and circuit breaker middleware."""

import time
from typing import Any, Callable
from rage_business_core.bases.middleware import Middleware
from rage_business_core.core_types.result import Result


class RetryMiddleware(Middleware):
    """Retries the use case N times with exponential backoff on failure."""

    def __init__(self, max_attempts: int = 3, base_delay: float = 0.1, max_delay: float = 5.0) -> None:
        self._max_attempts = max_attempts
        self._base_delay = base_delay
        self._max_delay = max_delay

    def handle(self, command: Any, next_fn: Callable[[Any], Result]) -> Result:
        last_err = None
        for attempt in range(self._max_attempts):
            result = next_fn(command)
            if result.is_ok():
                return result
            last_err = result.unwrap_err()
            if attempt < self._max_attempts - 1:
                delay = min(self._base_delay * (2 ** attempt), self._max_delay)
                time.sleep(delay)
        return Result.err(str(last_err))


class CircuitBreakerMiddleware(Middleware):
    """Opens circuit after N consecutive failures; closes after M seconds."""

    def __init__(self, failure_threshold: int = 5, open_seconds: float = 30.0) -> None:
        self._failure_threshold = failure_threshold
        self._open_seconds = open_seconds
        self._failures = 0
        self._last_failure_time: float = 0.0
        self._open = False

    def handle(self, command: Any, next_fn: Callable[[Any], Result]) -> Result:
        now = time.monotonic()
        if self._open:
            if now - self._last_failure_time >= self._open_seconds:
                self._open = False
                self._failures = 0
            else:
                return Result.err("Circuit breaker is open; try again later")

        result = next_fn(command)
        if result.is_ok():
            self._failures = 0
            return result
        self._failures += 1
        self._last_failure_time = now
        if self._failures >= self._failure_threshold:
            self._open = True
        return result
