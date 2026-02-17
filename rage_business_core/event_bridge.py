"""Bridges in-process EventBus to distributed EventPublisherPort.

Subscribe to local events and forward them to an external publisher (SQS, Kafka, etc.).
"""

from typing import List, Type
from rage_business_core.event_bus import EventBus
from rage_business_core.core_types.event_base import EventBase
from rage_business_core.interfaces.event_publisher_port import EventPublisherPort


class EventBridge:
    """Connects EventBus (in-process) to EventPublisherPort (cross-process).

    When any of the registered event types is emitted on the bus, the event
    is also published via the publisher (e.g. SQS, Kafka). The publisher
    adapter is responsible for serialization.

    Usage:
        bridge = EventBridge(event_bus, publisher, [OrderCreated, OrderCancelled])
        # Now emitting OrderCreated on the bus also calls publisher.publish(event)
    """

    def __init__(
        self,
        event_bus: EventBus,
        publisher: EventPublisherPort,
        event_types: List[Type[EventBase]],
    ) -> None:
        self._event_bus = event_bus
        self._publisher = publisher
        self._tokens: List[int] = []
        for event_type in event_types:
            token = event_bus.subscribe(event_type, self._forward)
            self._tokens.append(token)
        self._event_types = list(event_types)

    def _forward(self, event: EventBase) -> None:
        """Forward emitted event to the distributed publisher."""
        self._publisher.publish(event)

    def disconnect(self) -> None:
        """Unsubscribe from all event types (e.g. on shutdown)."""
        for event_type, token in zip(self._event_types, self._tokens):
            self._event_bus.unsubscribe(event_type, token)
        self._tokens.clear()
