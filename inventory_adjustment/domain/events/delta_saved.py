"""Domain event: DeltaSaved."""

from dataclasses import dataclass
from rage_business_core.core_types.event_base import EventBase


@dataclass
class DeltaSaved(EventBase):
    """Domain event: DeltaSaved. Fired when delta is saved during blackout."""

    item_id: str = ""
    delta: int = 0
    delta_id: str = ""
