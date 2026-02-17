"""Domain event: DeltasProcessed."""

from dataclasses import dataclass
from rage_business_core.core_types.event_base import EventBase


@dataclass
class DeltasProcessed(EventBase):
    """Domain event: DeltasProcessed. Fired when cron processes pending deltas."""

    processed_count: int = 0
    failed_count: int = 0
