"""Domain entity: BlackoutPeriod. No external deps."""

from dataclasses import dataclass
from datetime import time


@dataclass(frozen=True)
class BlackoutPeriod:
    """Entity: BlackoutPeriod. Configurable time window when updates are blocked."""

    start_time: time  # e.g., time(22, 0) for 10 PM
    end_time: time    # e.g., time(6, 0) for 6 AM
