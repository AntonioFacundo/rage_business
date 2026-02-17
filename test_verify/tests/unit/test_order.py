"""Unit tests for Order feature."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from rage_business_core.core_types.result import Result
from rage_business_core.event_bus import EventBus
from rage_business_core.mocks.txt_file_repository import TxtFileRepository
from domain.entities.order import Order
from application.commands.create_order_command import CreateOrderCommand
from application.use_cases.create_order import CreateOrderUseCase
from application.use_cases.list_orders import ListOrdersUseCase
from application.use_cases.get_order import GetOrderUseCase
from application.queries.get_order_query import GetOrderQuery
from application.queries.list_orders_query import ListOrdersQuery
from domain.events.order_created import OrderCreated

import tempfile
import os


class MockIdGenerator:
    def __init__(self):
        self._counter = 0

    def generate(self) -> str:
        self._counter += 1
        return f"id_{self._counter}"


def _make_repo():
    """Create a temp TxtFileRepository for testing."""
    tmp = tempfile.mktemp(suffix=".txt")
    return TxtFileRepository(tmp, Order), tmp


def test_create_order():
    repo, tmp = _make_repo()
    event_bus = EventBus()
    id_gen = MockIdGenerator()
    events_received = []
    event_bus.subscribe(OrderCreated, lambda e: events_received.append(e))

    use_case = CreateOrderUseCase(repo=repo, id_generator=id_gen, event_bus=event_bus)
    command = CreateOrderCommand(name="Test Order")
    result = use_case.execute(command)

    assert result.is_ok(), f"Expected ok, got: {result}"
    entity = result.unwrap()
    assert entity.id == "id_1"
    assert entity.name == "Test Order"
    assert len(events_received) == 1
    assert events_received[0].order_id == "id_1"

    os.unlink(tmp)
    print("  PASS: test_create_order")


def test_create_order_validation():
    repo, tmp = _make_repo()
    event_bus = EventBus()
    id_gen = MockIdGenerator()

    use_case = CreateOrderUseCase(repo=repo, id_generator=id_gen, event_bus=event_bus)
    command = CreateOrderCommand(name="")
    result = use_case.execute(command)

    assert result.is_err(), "Expected validation error"

    os.unlink(tmp)
    print("  PASS: test_create_order_validation")


def test_list_orders():
    repo, tmp = _make_repo()
    repo.save(Order(id="1", name="First"))
    repo.save(Order(id="2", name="Second"))

    use_case = ListOrdersUseCase(repo=repo)
    result = use_case.execute()

    assert result.is_ok()
    items = result.unwrap()
    assert len(items) == 2

    os.unlink(tmp)
    print("  PASS: test_list_orders")


def test_get_order():
    repo, tmp = _make_repo()
    repo.save(Order(id="1", name="Test"))

    use_case = GetOrderUseCase(repo=repo)
    query = GetOrderQuery(order_id="1")
    result = use_case.execute(query)

    assert result.is_ok()
    entity = result.unwrap()
    assert entity.name == "Test"

    os.unlink(tmp)
    print("  PASS: test_get_order")


def test_get_order_not_found():
    repo, tmp = _make_repo()

    use_case = GetOrderUseCase(repo=repo)
    query = GetOrderQuery(order_id="nonexistent")
    result = use_case.execute(query)

    assert result.is_err()

    os.unlink(tmp)
    print("  PASS: test_get_order_not_found")


if __name__ == "__main__":
    print(f"\nRunning Order tests...")
    print("-" * 40)
    test_create_order()
    test_create_order_validation()
    test_list_orders()
    test_get_order()
    test_get_order_not_found()
    print("\nAll Order tests passed!")
