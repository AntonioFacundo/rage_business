"""Port: InventoryApiPort. Contract for external inventory API."""

from typing import Protocol
from rage_business_core.core_types.result import Result
from domain.entities.inventory_item import InventoryItem


class InventoryApiPort(Protocol):
    """Contract for external inventory API. Implementations in infrastructure/outgoing.

    Required methods:
        - get_item(item_id) -> Result[InventoryItem, str]
        - update_quantity(item_id, new_quantity) -> Result[bool, str]
    """

    def get_item(self, item_id: str) -> Result[InventoryItem, str]:
        """Get current inventory item. Returns Result[InventoryItem, str]."""
        raise NotImplementedError(f"{type(self).__name__} must implement get_item(item_id)")

    def update_quantity(self, item_id: str, new_quantity: int) -> Result[bool, str]:
        """Update item quantity. Returns Result[bool, str]."""
        raise NotImplementedError(f"{type(self).__name__} must implement update_quantity(item_id, new_quantity)")
