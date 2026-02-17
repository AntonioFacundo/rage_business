"""Clock port. No implementation."""

from datetime import datetime
from typing import Protocol


class ClockPort(Protocol):
    """Contract for getting time. Implementations in platform/adapters.

    Required methods:
        - now_utc() -> datetime

    For determinism/replay: use implementation that returns recorded or fixed
    timestamps instead of real time.
    """

    def now_utc(self) -> datetime:
        """Get current UTC datetime (or recorded in replay)."""
        raise NotImplementedError(f"{type(self).__name__} must implement now_utc()")
