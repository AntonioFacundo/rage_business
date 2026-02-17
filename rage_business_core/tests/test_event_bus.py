"""Tests para EventBus."""

from rage_business_core.event_bus import EventBus
from rage_business_core.core_types.event_base import EventBase


class TestEvent(EventBase):
    """Evento de prueba."""
    def __init__(self, value: str):
        super().__init__()
        self.value = value


def test_event_bus_subscribe_emit():
    """Test subscribe y emit."""
    bus = EventBus()
    received = []
    
    def handler(event: TestEvent):
        received.append(event.value)
    
    bus.subscribe(TestEvent, handler)
    
    event = TestEvent("test")
    result = bus.emit(event)
    
    assert result.is_ok()
    assert received == ["test"]


def test_event_bus_priority():
    """Test que handlers se ejecutan por prioridad."""
    bus = EventBus()
    order = []
    
    bus.subscribe(TestEvent, lambda e: order.append(1), priority=1)
    bus.subscribe(TestEvent, lambda e: order.append(2), priority=2)
    bus.subscribe(TestEvent, lambda e: order.append(3), priority=0)
    
    bus.emit(TestEvent("test"))
    
    # Prioridad mayor primero
    assert order == [2, 1, 3]


def test_event_bus_cancel():
    """Test que evento cancelado detiene propagación."""
    bus = EventBus()
    received = []
    
    def cancel_handler(event: TestEvent):
        event.cancel()
        received.append("cancel")
    
    def normal_handler(event: TestEvent):
        received.append("normal")
    
    bus.subscribe(TestEvent, cancel_handler, intercept=True)
    bus.subscribe(TestEvent, normal_handler)
    
    bus.emit(TestEvent("test"))
    
    # Solo intercept se ejecuta
    assert received == ["cancel"]
