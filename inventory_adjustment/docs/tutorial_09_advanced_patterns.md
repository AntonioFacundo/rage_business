# Tutorial 9: Advanced Patterns

This tutorial covers advanced patterns available in the Rage Business Framework.

## Specification Pattern (Spec)

Use `Spec` for complex queries without coupling to SQL or storage:

```python
from rage_business_core.core_types.specification import Spec

# Single condition
spec = Spec.eq("status", "active")

# Combined
spec = Spec.and_(
    Spec.gte("created_at", "2025-01-01"),
    Spec.in_list("status", ["pending", "active"]),
)

# In repository
result = repo.find_where(spec)
count = repo.count_where(spec)
```

## Sagas (Compensation)

For multi-step operations that need to undo on failure:

```python
from rage_business_core.bases.saga_base import SagaBase
from rage_business_core.core_types.result import Result

class PlaceOrderSaga(SagaBase):
    def __init__(self, ...):
        super().__init__()
        self.add_step(
            "reserve_inventory",
            action=lambda: reserve(),
            compensation=lambda: release(),
        )
        self.add_step("charge_payment", action=charge, compensation=refund)

result = saga.execute()  # On failure, compensations run in reverse order
```

Generate a saga: `python rage.py saga:new place_order`

## Event Bridge (Local to Distributed)

Connect the in-process `EventBus` to an external publisher (SQS, Kafka):

```python
from rage_business_core.event_bridge import EventBridge

bridge = EventBridge(event_bus, publisher, [OrderCreated, OrderCancelled])
# Emitting OrderCreated on the bus also publishes via publisher
```

## Query Service (Relations)

Load an entity with related entities:

```python
from rage_business_core.bases.query_service import QueryService

qs = QueryService(order=order_repo, customer=customer_repo)
result = qs.get_with_relations("order", "ord_1", include=["customer"])
# -> {"entity": order, "customer": customer}
```

Convention: `Order` with `customer_id` and `include=["customer"]` looks up `customer_repo.get(order.customer_id)`.

## Soft Delete

Repositories support soft delete and restore:

```python
repo.soft_delete("id_1")  # Sets _deleted_at
repo.get("id_1")  # Returns None (excluded by default)
repo.get("id_1", include_deleted=True)  # Returns the entity
repo.restore("id_1")  # Clears _deleted_at
```

## Middleware: Rate Limit, Retry, Circuit Breaker, Idempotency

- **RateLimitMiddleware**: Sliding window per user/key.
- **RetryMiddleware**: Exponential backoff on failure.
- **CircuitBreakerMiddleware**: Open after N failures; close after M seconds.
- **IdempotencyMiddleware**: Skip re-execution when `command.idempotency_key` was already processed.

Wire them in your pipeline:

```python
pipeline.add(RateLimitMiddleware(max_calls=60, window_seconds=60))
pipeline.add(RetryMiddleware(max_attempts=3))
pipeline.add(CircuitBreakerMiddleware(failure_threshold=5, open_seconds=30))
result = pipeline.execute(command, use_case.execute)
```

## Health Check

Use `HealthPort` and `MockHealth` for readiness/liveness:

```python
from rage_business_core.mocks.mock_health import MockHealth

health = MockHealth()
health.register_repo("products", product_repo)
# GET /health -> health.check() -> {"status": "healthy", "components": {...}}
```

## Domain Services

Stateless logic that operates on entities:

```python
python rage.py service:new pricing
# Edit domain/services/pricing_service.py
```

## Next Steps

- Replace mocks with real implementations (see tutorials 02–08).
- Run `python rage.py doctor` to check project health and async/sync port usage.
