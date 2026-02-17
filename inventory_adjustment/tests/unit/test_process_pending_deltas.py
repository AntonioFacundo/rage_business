"""Tests for ProcessPendingDeltasUseCase."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from datetime import datetime, time
from rage_business_core.event_bus import EventBus
from application.use_cases.process_pending_deltas import ProcessPendingDeltasUseCase
from application.use_cases.verify_blackout_period import VerifyBlackoutPeriodUseCase
from application.commands.process_deltas_command import ProcessDeltasCommand
from domain.entities.pending_delta import PendingDelta
from domain.events.deltas_processed import DeltasProcessed
from domain.events.adjustment_failed import AdjustmentFailed
from tests.unit.mocks import (
    MockClock,
    MockInventoryApi,
    MockDeltaRepository,
    MockBlackoutConfig,
)


def test_process_pending_deltas_success():
    """Test: Process pending deltas one by one successfully."""
    # Setup: 7 AM (blackout ended at 6 AM)
    clock = MockClock(datetime(2026, 1, 27, 7, 0, 0))
    inventory_api = MockInventoryApi()
    inventory_api.set_item("item_1", 5)  # Current quantity
    inventory_api.set_item("item_2", 10)

    delta_repo = MockDeltaRepository()
    # Add pending deltas
    delta1 = PendingDelta(id="delta_1", item_id="item_1", delta=3, created_at=datetime(2026, 1, 27, 23, 0, 0))
    delta2 = PendingDelta(id="delta_2", item_id="item_2", delta=-2, created_at=datetime(2026, 1, 27, 23, 30, 0))
    delta_repo.save(delta1)
    delta_repo.save(delta2)

    event_bus = EventBus()
    blackout_config = MockBlackoutConfig()
    verify_blackout = VerifyBlackoutPeriodUseCase(clock, blackout_config)

    use_case = ProcessPendingDeltasUseCase(
        inventory_api=inventory_api,
        delta_repo=delta_repo,
        event_bus=event_bus,
        verify_blackout=verify_blackout,
    )

    # Track events
    events_received = []
    event_bus.subscribe(DeltasProcessed, lambda e: events_received.append(e))
    event_bus.subscribe(AdjustmentFailed, lambda e: events_received.append(e))

    # Execute
    command = ProcessDeltasCommand()
    result = use_case.execute(command)

    # Assertions
    assert result.is_ok()
    counts = result.unwrap()
    assert counts["processed"] == 2
    assert counts["failed"] == 0

    # Check API was called correctly (one by one)
    update_calls = inventory_api.get_update_calls()
    assert len(update_calls) == 2
    assert ("item_1", 8) in update_calls  # 5 + 3
    assert ("item_2", 8) in update_calls  # 10 - 2

    # Check deltas were deleted
    assert len(delta_repo.get_all()) == 0

    # Check event
    assert len([e for e in events_received if isinstance(e, DeltasProcessed)]) == 1
    event = [e for e in events_received if isinstance(e, DeltasProcessed)][0]
    assert event.processed_count == 2
    assert event.failed_count == 0


def test_process_pending_deltas_with_errors():
    """Test: Process deltas with some failures (item_2 not in API)."""
    # Setup: 7 AM
    clock = MockClock(datetime(2026, 1, 27, 7, 0, 0))
    inventory_api = MockInventoryApi()
    inventory_api.set_item("item_1", 5)
    # item_2 NOT set in API -> get_item("item_2") will return error

    delta_repo = MockDeltaRepository()
    delta1 = PendingDelta(id="delta_1", item_id="item_1", delta=3, created_at=datetime(2026, 1, 27, 23, 0, 0))
    delta2 = PendingDelta(id="delta_2", item_id="item_2", delta=-2, created_at=datetime(2026, 1, 27, 23, 30, 0))
    delta_repo.save(delta1)
    delta_repo.save(delta2)

    event_bus = EventBus()
    blackout_config = MockBlackoutConfig()
    verify_blackout = VerifyBlackoutPeriodUseCase(clock, blackout_config)

    use_case = ProcessPendingDeltasUseCase(
        inventory_api=inventory_api,
        delta_repo=delta_repo,
        event_bus=event_bus,
        verify_blackout=verify_blackout,
    )

    # Track events
    events_received = []
    event_bus.subscribe(DeltasProcessed, lambda e: events_received.append(e))
    event_bus.subscribe(AdjustmentFailed, lambda e: events_received.append(e))

    # Execute
    command = ProcessDeltasCommand()
    result = use_case.execute(command)

    # Assertions
    assert result.is_ok()
    counts = result.unwrap()
    assert counts["processed"] == 1
    assert counts["failed"] == 1

    # item_1 should be processed, item_2 should fail
    update_calls = inventory_api.get_update_calls()
    assert len(update_calls) == 1
    assert ("item_1", 8) in update_calls

    # delta_1 should be deleted, delta_2 should remain
    remaining_deltas = delta_repo.get_all()
    assert len(remaining_deltas) == 1
    assert remaining_deltas[0].id == "delta_2"

    # Check events
    assert len([e for e in events_received if isinstance(e, DeltasProcessed)]) == 1
    assert len([e for e in events_received if isinstance(e, AdjustmentFailed)]) == 1


def test_process_pending_deltas_during_blackout():
    """Test: Cannot process deltas during blackout period."""
    # Setup: 11 PM (in blackout)
    clock = MockClock(datetime(2026, 1, 27, 23, 0, 0))
    inventory_api = MockInventoryApi()
    delta_repo = MockDeltaRepository()
    event_bus = EventBus()
    blackout_config = MockBlackoutConfig()
    verify_blackout = VerifyBlackoutPeriodUseCase(clock, blackout_config)

    use_case = ProcessPendingDeltasUseCase(
        inventory_api=inventory_api,
        delta_repo=delta_repo,
        event_bus=event_bus,
        verify_blackout=verify_blackout,
    )

    # Execute
    command = ProcessDeltasCommand()
    result = use_case.execute(command)

    # Assertions
    assert result.is_err()
    assert "blackout" in result.unwrap_err().lower()


def test_process_pending_deltas_one_by_one():
    """Test: Deltas are processed one by one (API doesn't support batch)."""
    # Setup: 7 AM
    clock = MockClock(datetime(2026, 1, 27, 7, 0, 0))
    inventory_api = MockInventoryApi()
    inventory_api.set_item("item_1", 5)
    inventory_api.set_item("item_2", 10)
    inventory_api.set_item("item_3", 15)

    delta_repo = MockDeltaRepository()
    delta1 = PendingDelta(id="delta_1", item_id="item_1", delta=1, created_at=datetime(2026, 1, 27, 23, 0, 0))
    delta2 = PendingDelta(id="delta_2", item_id="item_2", delta=2, created_at=datetime(2026, 1, 27, 23, 10, 0))
    delta3 = PendingDelta(id="delta_3", item_id="item_3", delta=3, created_at=datetime(2026, 1, 27, 23, 20, 0))
    delta_repo.save(delta1)
    delta_repo.save(delta2)
    delta_repo.save(delta3)

    event_bus = EventBus()
    blackout_config = MockBlackoutConfig()
    verify_blackout = VerifyBlackoutPeriodUseCase(clock, blackout_config)

    use_case = ProcessPendingDeltasUseCase(
        inventory_api=inventory_api,
        delta_repo=delta_repo,
        event_bus=event_bus,
        verify_blackout=verify_blackout,
    )

    # Execute
    command = ProcessDeltasCommand()
    result = use_case.execute(command)

    # Assertions: all processed one by one
    assert result.is_ok()
    counts = result.unwrap()
    assert counts["processed"] == 3

    # Verify each was processed individually
    update_calls = inventory_api.get_update_calls()
    assert len(update_calls) == 3
    assert ("item_1", 6) in update_calls  # 5 + 1
    assert ("item_2", 12) in update_calls  # 10 + 2
    assert ("item_3", 18) in update_calls  # 15 + 3

    # All deltas deleted
    assert len(delta_repo.get_all()) == 0
