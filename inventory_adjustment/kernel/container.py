"""Composition root: wire ports to adapters, create use cases."""

import sys
from pathlib import Path

# Ensure project root is in path
_project_root = str(Path(__file__).parent.parent)
_framework_root = str(Path(__file__).parent.parent.parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)
if _framework_root not in sys.path:
    sys.path.insert(0, _framework_root)

# Outgoing adapters
from infrastructure.outgoing.inventory_api_adapter import InventoryApiAdapter
from infrastructure.outgoing.delta_repository_adapter import TxtFileDeltaRepository
from infrastructure.outgoing.notification_adapter import ConsoleNotificationAdapter
from infrastructure.outgoing.blackout_config_adapter import InMemoryBlackoutConfigAdapter
from infrastructure.outgoing.clock_adapter import RealClockAdapter

from rage_business_core.event_bus import EventBus
from rage_business_core.interfaces.clock_port import ClockPort
from rage_business_core.interfaces.id_generator_port import IdGeneratorPort

# Use cases
from application.use_cases.adjust_inventory import AdjustInventoryUseCase
from application.use_cases.process_pending_deltas import ProcessPendingDeltasUseCase
from application.use_cases.verify_blackout_period import VerifyBlackoutPeriodUseCase


class Container:
    """Dependency injection container. Wires ports to adapters.

    Adapters used:
    - InventoryApiAdapter: TXT file mock (replace with httpx for real API)
    - TxtFileDeltaRepository: TXT file storage (replace with SQLAlchemy)
    - ConsoleNotificationAdapter: Console print (replace with WebSocket/SSE)
    - InMemoryBlackoutConfigAdapter: In-memory config (replace with DB/config file)
    - RealClockAdapter: System clock (replace with FixedClockAdapter for testing)
    """

    def __init__(
        self,
        clock: ClockPort = None,
        id_generator: IdGeneratorPort = None,
    ):
        """Initialize container with configuration."""
        # Core infrastructure
        self._event_bus = EventBus()
        self._clock = clock or RealClockAdapter()
        self._id_generator = id_generator or self._create_default_id_generator()

        # Outgoing adapters (port implementations)
        self._inventory_api = InventoryApiAdapter()
        self._delta_repo = TxtFileDeltaRepository()
        self._notification = ConsoleNotificationAdapter()
        self._blackout_config = InMemoryBlackoutConfigAdapter()

        # Use cases (inject ports)
        self._verify_blackout = VerifyBlackoutPeriodUseCase(
            clock=self._clock,
            blackout_config=self._blackout_config,
        )

        self._adjust_inventory = AdjustInventoryUseCase(
            inventory_api=self._inventory_api,
            delta_repo=self._delta_repo,
            notification=self._notification,
            clock=self._clock,
            id_generator=self._id_generator,
            event_bus=self._event_bus,
            verify_blackout=self._verify_blackout,
        )

        self._process_deltas = ProcessPendingDeltasUseCase(
            inventory_api=self._inventory_api,
            delta_repo=self._delta_repo,
            event_bus=self._event_bus,
            verify_blackout=self._verify_blackout,
        )

    def _create_default_id_generator(self) -> IdGeneratorPort:
        import uuid

        class DefaultIdGenerator:
            def generate(self) -> str:
                return str(uuid.uuid4())[:8]

        return DefaultIdGenerator()

    # Use case getters
    def get_adjust_inventory_use_case(self) -> AdjustInventoryUseCase:
        return self._adjust_inventory

    def get_process_deltas_use_case(self) -> ProcessPendingDeltasUseCase:
        return self._process_deltas

    def get_verify_blackout_use_case(self) -> VerifyBlackoutPeriodUseCase:
        return self._verify_blackout

    # Adapter getters
    def get_event_bus(self) -> EventBus:
        return self._event_bus

    def get_inventory_api(self) -> InventoryApiAdapter:
        return self._inventory_api

    def get_delta_repository(self) -> TxtFileDeltaRepository:
        return self._delta_repo

    def get_notification_adapter(self) -> ConsoleNotificationAdapter:
        return self._notification

    def get_blackout_config(self) -> InMemoryBlackoutConfigAdapter:
        return self._blackout_config


# Global container
_container = None


def get_container() -> Container:
    global _container
    if _container is None:
        _container = Container()
    return _container


def set_container(container: Container):
    global _container
    _container = container
