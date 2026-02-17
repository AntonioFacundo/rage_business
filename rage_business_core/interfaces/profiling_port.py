"""Profiling/tracing port. No implementation."""

from typing import Protocol, Optional, Any


class ProfilingPort(Protocol):
    """Contract for profiling/tracing. Implementations in platform/adapters.

    Required methods:
        - start_span(name, **kwargs) -> Any
        - end_span(span_id, **kwargs) -> None
        - record_metric(name, value, **kwargs) -> None

    For metrics, spans, timing, etc. Without binding to OpenTelemetry/etc.
    """

    def start_span(self, name: str, **kwargs: Any) -> Any:
        """Start a span. Returns span_id or context."""
        raise NotImplementedError(f"{type(self).__name__} must implement start_span(name)")

    def end_span(self, span_id: Any, **kwargs: Any) -> None:
        """End a span."""
        raise NotImplementedError(f"{type(self).__name__} must implement end_span(span_id)")

    def record_metric(self, name: str, value: float, **kwargs: Any) -> None:
        """Record a metric."""
        raise NotImplementedError(f"{type(self).__name__} must implement record_metric(name, value)")
