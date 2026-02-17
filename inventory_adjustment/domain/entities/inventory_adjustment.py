"""Domain entity: InventoryAdjustment. No external deps."""

from dataclasses import dataclass
from enum import Enum


class AdjustmentStatus(Enum):
    """Status of an inventory adjustment."""
    PENDING = "pending"
    APPLIED = "applied"
    FAILED = "failed"


@dataclass(frozen=True)
class InventoryAdjustment:
    """Entity: InventoryAdjustment. Represents an adjustment attempt."""

    item_id: str
    current_quantity: int
    new_quantity: int
    status: AdjustmentStatus
    # Timestamp can be added if needed
