"""Domain event: InventoryAdjusted."""

from dataclasses import dataclass
from rage_business_core.core_types.event_base import EventBase


@dataclass
class InventoryAdjusted(EventBase):
    """Domain event: InventoryAdjusted. Fired when adjustment is applied directly."""

    item_id: str = ""
    old_quantity: int = 0
    new_quantity: int = 0
