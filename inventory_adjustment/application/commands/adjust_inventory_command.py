"""Command: AdjustInventoryCommand. Input DTO for use case."""

from dataclasses import dataclass


@dataclass(frozen=True)
class AdjustInventoryCommand:
    """Command for AdjustInventory use case."""

    item_id: str
    current_quantity: int
    new_quantity: int
