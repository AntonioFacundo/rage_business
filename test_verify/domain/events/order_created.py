"""Domain event: OrderCreated."""

from dataclasses import dataclass
from rage_business_core.core_types.event_base import EventBase


@dataclass
class OrderCreated(EventBase):
    """Emitted when a new Order is created."""

    order_id: str = ""
    name: str = ""
