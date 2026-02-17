"""Domain entity: PendingDelta. No external deps."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class PendingDelta:
    """Entity: PendingDelta. Delta saved during blackout period."""

    id: str
    item_id: str
    delta: int  # Change amount (new_quantity - current_quantity)
    created_at: datetime
