"""Port for publishing events outside the process. No implementation."""

from typing import Protocol
from rage_business_core.core_types.event_base import EventBase
from rage_business_core.core_types.result import Result


class EventPublisherPort(Protocol):
    """Contract for publishing events (queue, bus, etc.). Implementations in platform/adapters.

    Required methods:
        - publish(event) -> Result[bool, str]
    """

    def publish(self, event: EventBase) -> Result[bool, str]:
        """Publish event outside the process (queue, bus, etc.)."""
        raise NotImplementedError(f"{type(self).__name__} must implement publish(event)")
