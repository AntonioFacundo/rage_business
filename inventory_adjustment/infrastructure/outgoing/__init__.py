"""Outgoing adapters: persistence, cache, external APIs."""

from infrastructure.outgoing.inventory_api_adapter import InventoryApiAdapter
from infrastructure.outgoing.delta_repository_adapter import TxtFileDeltaRepository
from infrastructure.outgoing.notification_adapter import ConsoleNotificationAdapter
from infrastructure.outgoing.blackout_config_adapter import InMemoryBlackoutConfigAdapter
from infrastructure.outgoing.clock_adapter import RealClockAdapter, FixedClockAdapter

__all__ = [
    "InventoryApiAdapter",
    "TxtFileDeltaRepository",
    "ConsoleNotificationAdapter",
    "InMemoryBlackoutConfigAdapter",
    "RealClockAdapter",
    "FixedClockAdapter",
]
