"""Outgoing adapter: ClockAdapter. Implements ClockPort."""

from datetime import datetime, timezone
from rage_business_core.interfaces.clock_port import ClockPort


class RealClockAdapter(ClockPort):
    """Real clock implementation. Returns current UTC time."""

    def now_utc(self) -> datetime:
        """Get current UTC datetime."""
        return datetime.now(timezone.utc)


class FixedClockAdapter(ClockPort):
    """Fixed clock for testing/replay. Returns fixed time."""

    def __init__(self, fixed_time: datetime):
        """Initialize with fixed time."""
        self._fixed_time = fixed_time

    def now_utc(self) -> datetime:
        """Get fixed UTC datetime."""
        return self._fixed_time

    def set_time(self, new_time: datetime):
        """Update fixed time (for testing)."""
        self._fixed_time = new_time
