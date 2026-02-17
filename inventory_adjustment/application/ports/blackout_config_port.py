"""Port: BlackoutConfigPort. Contract for blackout period configuration."""

from typing import Protocol
from rage_business_core.core_types.result import Result
from domain.entities.blackout_period import BlackoutPeriod


class BlackoutConfigPort(Protocol):
    """Contract for blackout period configuration. Implementations in infrastructure/outgoing.

    Required methods:
        - get_blackout_period() -> Result[BlackoutPeriod, str]
    """

    def get_blackout_period(self) -> Result[BlackoutPeriod, str]:
        """Get configured blackout period. Returns Result[BlackoutPeriod, str]."""
        raise NotImplementedError(f"{type(self).__name__} must implement get_blackout_period()")
