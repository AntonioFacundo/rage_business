"""Health check port. No implementation."""

from typing import Protocol, Dict, Any
from rage_business_core.core_types.result import Result


class HealthPort(Protocol):
    """Contract for health checks. Implementations in infrastructure.

    Required: check() -> Result[dict, str]
    Returned dict: {"status": "healthy"|"degraded"|"unhealthy", "components": {...}}
    """

    def check(self) -> Result[Dict[str, Any], str]:
        """Run health checks. Returns status and optional component details."""
        raise NotImplementedError(f"{type(self).__name__} must implement check()")
