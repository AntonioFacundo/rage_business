"""Tests for AdjustInventoryUseCase."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from datetime import datetime, time
from rage_business_core.event_bus import EventBus
from rage_business_core.core_types.result import Result
from application.use_cases.adjust_inventory import AdjustInventoryUseCase
from application.use_cases.verify_blackout_period import VerifyBlackoutPeriodUseCase
from application.commands.adjust_inventory_command import AdjustInventoryCommand
from domain.events.inventory_adjusted import InventoryAdjusted
from domain.events.delta_saved import DeltaSaved
from domain.events.adjustment_failed import AdjustmentFailed
from tests.unit.mocks import (
    MockClock,
    MockIdGenerator,
    MockInventoryApi,
    MockDeltaRepository,
    MockNotification,
    MockBlackoutConfig,
)


def test_adjust_inventory_outside_blackout():
    """Test: Adjustment outside blackout period updates API directly."""
    # Setup: 2 PM (not in blackout 10 PM - 6 AM)
    clock = MockClock(datetime(2026, 1, 27, 14, 0, 0))
    inventory_api = MockInventoryApi()
    inventory_api.set_item("item_1", 5)
    delta_repo = MockDeltaRepository()
    notification = MockNotification()
    id_generator = MockIdGenerator()
    event_bus = EventBus()
    blackout_config = MockBlackoutConfig()
    verify_blackout = VerifyBlackoutPeriodUseCase(clock, blackout_config)

    use_case = AdjustInventoryUseCase(
        inventory_api=inventory_api,
        delta_repo=delta_repo,
        notification=notification,
        clock=clock,
        id_generator=id_generator,
        event_bus=event_bus,
        verify_blackout=verify_blackout,
    )

    # Track events
    events_received = []
    event_bus.subscribe(InventoryAdjusted, lambda e: events_received.append(e))
    event_bus.subscribe(DeltaSaved, lambda e: events_received.append(e))

    # Execute: adjust 5 -> 10
    command = AdjustInventoryCommand(item_id="item_1", current_quantity=5, new_quantity=10)
    result = use_case.execute(command)

    # Assertions
    assert result.is_ok()
    assert len(inventory_api.get_update_calls()) == 1
    assert inventory_api.get_update_calls()[0] == ("item_1", 10)
    assert len(delta_repo.get_all()) == 0  # No delta saved
    assert len([n for n in notification.get_notifications() if n["type"] == "adjustment_applied"]) == 1
    assert len([e for e in events_received if isinstance(e, InventoryAdjusted)]) == 1
    assert len([e for e in events_received if isinstance(e, DeltaSaved)]) == 0


def test_adjust_inventory_during_blackout():
    """Test: Adjustment during blackout saves delta and notifies UI."""
    # Setup: 11 PM (in blackout 10 PM - 6 AM)
    clock = MockClock(datetime(2026, 1, 27, 23, 0, 0))
    inventory_api = MockInventoryApi()
    inventory_api.set_item("item_1", 5)
    delta_repo = MockDeltaRepository()
    notification = MockNotification()
    id_generator = MockIdGenerator()
    event_bus = EventBus()
    blackout_config = MockBlackoutConfig()
    verify_blackout = VerifyBlackoutPeriodUseCase(clock, blackout_config)

    use_case = AdjustInventoryUseCase(
        inventory_api=inventory_api,
        delta_repo=delta_repo,
        notification=notification,
        clock=clock,
        id_generator=id_generator,
        event_bus=event_bus,
        verify_blackout=verify_blackout,
    )

    # Track events
    events_received = []
    event_bus.subscribe(InventoryAdjusted, lambda e: events_received.append(e))
    event_bus.subscribe(DeltaSaved, lambda e: events_received.append(e))

    # Execute: adjust 5 -> 10
    command = AdjustInventoryCommand(item_id="item_1", current_quantity=5, new_quantity=10)
    result = use_case.execute(command)

    # Assertions
    assert result.is_ok()
    assert len(inventory_api.get_update_calls()) == 0  # No direct update
    deltas = delta_repo.get_all()
    assert len(deltas) == 1
    assert deltas[0].item_id == "item_1"
    assert deltas[0].delta == 5  # 10 - 5
    assert len([n for n in notification.get_notifications() if n["type"] == "delta_saved"]) == 1
    assert len([e for e in events_received if isinstance(e, DeltaSaved)]) == 1
    assert len([e for e in events_received if isinstance(e, InventoryAdjusted)]) == 0


def test_adjust_inventory_api_error():
    """Test: Error updating API emits AdjustmentFailed event."""
    # Setup: 2 PM (not in blackout)
    clock = MockClock(datetime(2026, 1, 27, 14, 0, 0))
    inventory_api = MockInventoryApi()
    inventory_api.set_item("item_1", 5)
    inventory_api.set_should_fail(True, "API connection failed")
    delta_repo = MockDeltaRepository()
    notification = MockNotification()
    id_generator = MockIdGenerator()
    event_bus = EventBus()
    blackout_config = MockBlackoutConfig()
    verify_blackout = VerifyBlackoutPeriodUseCase(clock, blackout_config)

    use_case = AdjustInventoryUseCase(
        inventory_api=inventory_api,
        delta_repo=delta_repo,
        notification=notification,
        clock=clock,
        id_generator=id_generator,
        event_bus=event_bus,
        verify_blackout=verify_blackout,
    )

    # Track events
    events_received = []
    event_bus.subscribe(AdjustmentFailed, lambda e: events_received.append(e))

    # Execute: adjust 5 -> 10
    command = AdjustInventoryCommand(item_id="item_1", current_quantity=5, new_quantity=10)
    result = use_case.execute(command)

    # Assertions
    assert result.is_err()
    assert len([e for e in events_received if isinstance(e, AdjustmentFailed)]) == 1
    assert events_received[0].item_id == "item_1"
    assert "API connection failed" in events_received[0].error_message
    assert len([n for n in notification.get_notifications() if n["type"] == "error"]) == 1


def test_adjust_inventory_save_delta_error():
    """Test: Error saving delta during blackout emits AdjustmentFailed."""
    # Setup: 11 PM (in blackout)
    clock = MockClock(datetime(2026, 1, 27, 23, 0, 0))
    inventory_api = MockInventoryApi()
    inventory_api.set_item("item_1", 5)
    delta_repo = MockDeltaRepository()
    # Make delta repo fail
    notification = MockNotification()
    id_generator = MockIdGenerator()
    event_bus = EventBus()
    blackout_config = MockBlackoutConfig()
    verify_blackout = VerifyBlackoutPeriodUseCase(clock, blackout_config)

    class FailingDeltaRepo(MockDeltaRepository):
        def save(self, delta):
            return Result.err("Database error")

    failing_delta_repo = FailingDeltaRepo()

    use_case = AdjustInventoryUseCase(
        inventory_api=inventory_api,
        delta_repo=failing_delta_repo,
        notification=notification,
        clock=clock,
        id_generator=id_generator,
        event_bus=event_bus,
        verify_blackout=verify_blackout,
    )

    # Track events
    events_received = []
    event_bus.subscribe(AdjustmentFailed, lambda e: events_received.append(e))

    # Execute
    command = AdjustInventoryCommand(item_id="item_1", current_quantity=5, new_quantity=10)
    result = use_case.execute(command)

    # Assertions
    assert result.is_err()
    assert len([e for e in events_received if isinstance(e, AdjustmentFailed)]) == 1
    assert "Failed to save delta" in events_received[0].error_message
