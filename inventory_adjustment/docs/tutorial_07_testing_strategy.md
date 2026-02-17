# Tutorial 07: Testing Strategy

## The Testing Pyramid

```
         /  E2E  \          Few, slow, expensive
        /----------\
       / Integration \      Some, medium speed
      /----------------\
     /    Unit Tests     \  Many, fast, cheap
    /______________________\
```

## Unit Tests (domain + application)

Test business logic with mocks. No real infrastructure.

```python
# tests/unit/test_create_product.py

from rage_business_core.mocks.txt_file_repository import TxtFileRepository
from rage_business_core.event_bus import EventBus
from domain.entities.product import Product
from application.commands.create_product_command import CreateProductCommand
from application.use_cases.create_product import CreateProductUseCase
import tempfile, os


class MockIdGenerator:
    def __init__(self):
        self._counter = 0
    def generate(self) -> str:
        self._counter += 1
        return f"id_{self._counter}"


def test_create_product_success():
    """Test: creating a product with valid data."""
    repo = TxtFileRepository(tempfile.mktemp(suffix=".txt"), Product)
    event_bus = EventBus()
    id_gen = MockIdGenerator()
    events = []
    event_bus.subscribe(ProductCreated, lambda e: events.append(e))

    use_case = CreateProductUseCase(repo=repo, id_generator=id_gen, event_bus=event_bus)
    result = use_case.execute(CreateProductCommand(name="Widget"))

    assert result.is_ok()
    assert result.unwrap().name == "Widget"
    assert len(events) == 1


def test_create_product_validation_error():
    """Test: empty name is rejected."""
    repo = TxtFileRepository(tempfile.mktemp(suffix=".txt"), Product)
    event_bus = EventBus()
    id_gen = MockIdGenerator()

    use_case = CreateProductUseCase(repo=repo, id_generator=id_gen, event_bus=event_bus)
    result = use_case.execute(CreateProductCommand(name=""))

    assert result.is_err()
    assert "empty" in result.unwrap_err().lower()
```

**What to test:**
- Happy path (valid input -> expected output)
- Validation errors (invalid commands are rejected)
- Edge cases (empty lists, not found, duplicates)
- Event emission (correct events are emitted)

## Integration Tests (with real adapters)

Test that adapters work correctly with real infrastructure.

```python
# tests/integration/test_product_repository.py

from infrastructure.outgoing.product_txt_repository import ProductTxtRepository
from domain.entities.product import Product
import tempfile, os


def test_save_and_get():
    """Test: save then retrieve a product."""
    repo = ProductTxtRepository(tempfile.mktemp(suffix=".txt"))
    product = Product(id="1", name="Widget")

    save_result = repo.save(product)
    assert save_result.is_ok()

    get_result = repo.get("1")
    assert get_result.is_ok()
    assert get_result.unwrap().name == "Widget"


def test_pagination():
    """Test: pagination works correctly."""
    repo = ProductTxtRepository(tempfile.mktemp(suffix=".txt"))
    for i in range(25):
        repo.save(Product(id=str(i), name=f"Product {i}"))

    result = repo.find_paginated(page=1, page_size=10)
    assert result.is_ok()
    page = result.unwrap()
    assert len(page.items) == 10
    assert page.total_items == 25
    assert page.total_pages == 3
    assert page.has_next is True
```

## Running Tests

```bash
# Run all tests
python -m pytest tests/

# Run only unit tests
python -m pytest tests/unit/

# Run only integration tests
python -m pytest tests/integration/

# Run tests for a specific feature
python tests/unit/test_product.py

# Run with verbose output
python -m pytest tests/ -v
```

## Testing Tips

1. **Each test is independent** - Don't rely on test execution order
2. **Use temp files for TXT repos** - `tempfile.mktemp(suffix=".txt")`
3. **Clean up after tests** - `os.unlink(tmp_file)` or use `pytest tmp_path`
4. **Test the use case, not the adapter** - Unit tests should mock infrastructure
5. **Name tests clearly** - `test_create_product_with_empty_name_fails`

## Mocking External Services

```python
from rage_business_core.mocks import MockHttpClient, InMemoryQueue, InMemoryCache

# Mock HTTP API
http = MockHttpClient()
http.stub("GET", "https://api.example.com/items/1",
          HttpResponse(200, {"id": "1", "name": "Widget"}))

# Mock Queue
queue = InMemoryQueue()
queue.send("orders", {"order_id": "123"})
assert queue.pending_count("orders") == 1

# Mock Cache
cache = InMemoryCache()
cache.set("user:1", {"name": "Alice"})
assert cache.has("user:1")
```

## Key Points

- Unit tests use `TxtFileRepository` with temp files (fast, no setup)
- Integration tests use real adapters (slower, need infrastructure)
- Mocks from `rage_business_core.mocks` cover all common scenarios
- Test behavior, not implementation details
