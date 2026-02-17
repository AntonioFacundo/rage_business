"""Base for domain events. No external dependencies."""

from abc import ABC
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict
import uuid


def _utc_now_iso() -> str:
    """Get current UTC time as ISO8601 string."""
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


@dataclass
class EventBase(ABC):
    """Base for all domain events."""

    _event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    _occurred_at: str = field(default_factory=_utc_now_iso)
    _cancelled: bool = False

    def get_event_id(self) -> str:
        """Get unique event ID."""
        return self._event_id

    def get_occurred_at(self) -> str:
        """Get ISO8601 timestamp of the event."""
        return self._occurred_at

    def is_cancelled(self) -> bool:
        """Check if event was cancelled."""
        return self._cancelled

    def cancel(self) -> None:
        """Cancel the event (prevents other handlers from processing it)."""
        self._cancelled = True

    def get_event_type(self) -> str:
        """Get event type name."""
        return self.__class__.__name__

    def to_payload(self) -> Dict[str, Any]:
        """Serializable payload for log/replay. Override in subclasses."""
        return {
            "event_type": self.get_event_type(),
            "event_id": self._event_id,
            "occurred_at": self._occurred_at,
        }
