"""Base class for rich domain entities with behavior. No external dependencies."""

from dataclasses import dataclass, field
from typing import List, Any
from rage_business_core.core_types.result import Result


@dataclass
class EntityBase:
    """Base for rich domain entities that have behavior (not just data).

    Unlike frozen dataclasses, EntityBase allows mutation through domain methods.
    Use this when your entity needs:
    - Computed properties (e.g. Order.total from items)
    - State transitions (e.g. Order.cancel(), Order.ship())
    - Validation rules (e.g. Order.validate())
    - Domain event collection (e.g. Order.apply_event())

    Always has an 'id' field.

    Usage:
        @dataclass
        class Order(EntityBase):
            customer_id: str = ""
            status: str = "pending"
            items: List[OrderItem] = field(default_factory=list)

            @property
            def total(self) -> float:
                return sum(item.price * item.quantity for item in self.items)

            def cancel(self) -> Result:
                if self.status == "shipped":
                    return Result.err("Cannot cancel shipped order")
                self.status = "cancelled"
                return Result.ok(True)

            def add_item(self, item: OrderItem) -> Result:
                if self.status != "pending":
                    return Result.err("Cannot add items to non-pending order")
                self.items.append(item)
                return Result.ok(True)

            def validate(self) -> Result:
                if not self.customer_id:
                    return Result.err("customer_id is required")
                if not self.items:
                    return Result.err("Order must have at least one item")
                return Result.ok(True)

    For simple CRUD entities without behavior, use @dataclass(frozen=True) instead.
    """

    id: str = ""

    def validate(self) -> Result:
        """Validate entity state. Override in subclasses.

        Returns:
            Result.ok(True) if valid, Result.err(message) if invalid.
        """
        if not self.id:
            return Result.err(f"{type(self).__name__}.id cannot be empty")
        return Result.ok(True)

    def _collect_events(self) -> list:
        """Get collected domain events. Override if using event sourcing."""
        return getattr(self, "_domain_events", [])

    def _add_event(self, event) -> None:
        """Add a domain event to this entity's collection."""
        if not hasattr(self, "_domain_events"):
            self._domain_events = []
        self._domain_events.append(event)

    def _clear_events(self) -> list:
        """Clear and return collected domain events."""
        events = self._collect_events()
        self._domain_events = []
        return events
