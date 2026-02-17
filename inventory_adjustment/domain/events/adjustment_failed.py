"""Domain event: AdjustmentFailed."""

from dataclasses import dataclass
from rage_business_core.core_types.event_base import EventBase


@dataclass
class AdjustmentFailed(EventBase):
    """Domain event: AdjustmentFailed. Fired when adjustment fails."""

    item_id: str = ""
    error_message: str = ""
