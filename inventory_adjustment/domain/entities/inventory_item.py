"""Domain entity: InventoryItem. No external deps."""

from dataclasses import dataclass


@dataclass(frozen=True)
class InventoryItem:
    """Entity: InventoryItem. Represents an item in inventory."""

    id: str
    current_quantity: int
    # Additional fields can be added (name, sku, etc.)
