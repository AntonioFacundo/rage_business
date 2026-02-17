"""Mocks for ports used in tests."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from typing import List, Optional
from datetime import datetime, time
from rage_business_core.core_types.result import Result
from rage_business_core.interfaces.clock_port import ClockPort
from rage_business_core.interfaces.id_generator_port import IdGeneratorPort
from domain.entities.inventory_item import InventoryItem
from domain.entities.blackout_period import BlackoutPeriod
from domain.entities.pending_delta import PendingDelta
from application.ports.inventory_api_port import InventoryApiPort
from application.ports.delta_repository_port import DeltaRepositoryPort
from application.ports.notification_port import NotificationPort
from application.ports.blackout_config_port import BlackoutConfigPort


class MockClock(ClockPort):
    """Mock clock for tests."""

    def __init__(self, fixed_time: datetime):
        self._fixed_time = fixed_time

    def now_utc(self) -> datetime:
        return self._fixed_time

    def set_time(self, new_time: datetime):
        self._fixed_time = new_time


class MockIdGenerator(IdGeneratorPort):
    """Mock ID generator for tests."""

    def __init__(self):
        self._counter = 0

    def generate(self) -> str:
        self._counter += 1
        return f"id_{self._counter}"


class MockInventoryApi(InventoryApiPort):
    """Mock inventory API for tests."""

    def __init__(self):
        self._items: dict = {}
        self._update_calls: List[tuple] = []
        self._should_fail = False
        self._fail_message = "API error"

    def set_item(self, item_id: str, quantity: int):
        self._items[item_id] = InventoryItem(id=item_id, current_quantity=quantity)

    def get_item(self, item_id: str) -> Result:
        if self._should_fail:
            return Result.err(self._fail_message)
        if item_id not in self._items:
            return Result.err(f"Item {item_id} not found")
        return Result.ok(self._items[item_id])

    def update_quantity(self, item_id: str, new_quantity: int) -> Result:
        if self._should_fail:
            return Result.err(self._fail_message)
        if item_id not in self._items:
            return Result.err(f"Item {item_id} not found")
        self._items[item_id] = InventoryItem(id=item_id, current_quantity=new_quantity)
        self._update_calls.append((item_id, new_quantity))
        return Result.ok(True)

    def set_should_fail(self, should_fail: bool, message: str = "API error"):
        self._should_fail = should_fail
        self._fail_message = message

    def get_update_calls(self) -> List[tuple]:
        return self._update_calls.copy()


class MockDeltaRepository(DeltaRepositoryPort):
    """Mock delta repository for tests."""

    def __init__(self):
        self._deltas: dict = {}

    def save(self, delta: PendingDelta) -> Result:
        self._deltas[delta.id] = delta
        return Result.ok(delta)

    def get_all_pending(self) -> Result:
        return Result.ok(list(self._deltas.values()))

    def delete(self, delta_id: str) -> Result:
        if delta_id not in self._deltas:
            return Result.err(f"Delta {delta_id} not found")
        del self._deltas[delta_id]
        return Result.ok(True)

    def get_all(self) -> List[PendingDelta]:
        return list(self._deltas.values())


class MockNotification(NotificationPort):
    """Mock notification port for tests."""

    def __init__(self):
        self._notifications: List[dict] = []

    def notify_delta_saved(self, item_id: str, delta: int) -> Result:
        self._notifications.append({"type": "delta_saved", "item_id": item_id, "delta": delta})
        return Result.ok(True)

    def notify_adjustment_applied(self, item_id: str, new_quantity: int) -> Result:
        self._notifications.append({"type": "adjustment_applied", "item_id": item_id, "new_quantity": new_quantity})
        return Result.ok(True)

    def notify_error(self, item_id: str, error_message: str) -> Result:
        self._notifications.append({"type": "error", "item_id": item_id, "error": error_message})
        return Result.ok(True)

    def get_notifications(self) -> List[dict]:
        return self._notifications.copy()

    def clear(self):
        self._notifications.clear()


class MockBlackoutConfig(BlackoutConfigPort):
    """Mock blackout config for tests."""

    def __init__(self, blackout_period: Optional[BlackoutPeriod] = None):
        if blackout_period is None:
            self._blackout_period = BlackoutPeriod(
                start_time=time(22, 0),
                end_time=time(6, 0),
            )
        else:
            self._blackout_period = blackout_period

    def get_blackout_period(self) -> Result:
        return Result.ok(self._blackout_period)

    def set_blackout_period(self, period: BlackoutPeriod):
        self._blackout_period = period
