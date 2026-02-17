# Use Cases — Rage Business Core & Toolkit

Concrete scenarios for using the framework: from bootstrapping a project to adding features, swapping infrastructure, and running tests. All examples assume you run commands from the **repository root** (or use `--root` to point to a project).

---

## Use Case 1: Start a New Project and Add a Full Feature

**Goal:** Create a new service from scratch and have a working feature (entity + use cases + console + tests) in minutes.

**Steps:**

1. **Initialize the project** (creates `domain/`, `application/`, `infrastructure/`, `kernel/`, `tests/`, `data/`, `docs/`, `main.py`, `pyproject.toml`, etc.):

   ```bash
   python rage.py project:init my_catalog
   cd my_catalog
   ```

2. **Generate a complete feature** (e.g. "product"):

   ```bash
   python ../rage.py feature:new product
   ```

   This creates:
   - Domain: `Product` entity, `ProductCreated` event
   - Application: `ProductRepositoryPort`, `CreateProductCommand`, `ListProductsQuery`, `GetProductQuery`, use cases (create, list, get)
   - Infrastructure: TXT repository adapter, console menu adapter
   - Tests: `tests/unit/test_product.py`
   - Updates `kernel/container.py` and `main.py`

3. **Run the app** (interactive console):

   ```bash
   python main.py
   ```

4. **Run tests**:

   ```bash
   python tests/unit/test_product.py
   # or
   python -m pytest tests/unit/ -v
   ```

**Outcome:** A runnable project with one feature, no database or REST API required. You can demo or iterate on business rules using the console and TXT storage.

---

## Use Case 2: Add a New Entity and Use Case to an Existing Project

**Goal:** Extend an existing project (e.g. `my_catalog`) with a new concept (e.g. "order") without touching existing code.

**Steps:**

1. **Create the entity:**

   ```bash
   python rage.py entity:new order
   ```

2. **Create a domain event** (e.g. when an order is placed):

   ```bash
   python rage.py event:new order_placed
   ```

3. **Create a port** (e.g. order repository):

   ```bash
   python rage.py port:new order_repository
   ```

4. **Create command and use case:**

   ```bash
   python rage.py command:new place_order
   python rage.py use_case:new place_order
   ```

5. **Create outgoing adapter** (TXT for now):

   ```bash
   python rage.py adapter:new order
   ```

6. **Create incoming adapter** (console menu):

   ```bash
   python rage.py incoming:new order --type console
   ```

7. **Wire everything in** `kernel/container.py` and `main.py` (add the new use case, adapter, and menu entry). The CLI may have already updated these if you used `feature:new order` instead; for fine-grained control, the individual commands above give you full control.

**Alternative:** Use a single command to generate the full feature:

   ```bash
   python rage.py feature:new order
   ```

   Then extend the generated entity/events/use cases by hand if your domain is more complex.

**Outcome:** New capability (e.g. orders) integrated with the same architecture; domain and application still depend only on rage_business_core and ports.

---

## Use Case 3: Add a New Port and Adapter (e.g. Payment Gateway)

**Goal:** Introduce an external dependency (payments) behind a port so the domain stays free of infrastructure details.

**Steps:**

1. **Define the port** in the application layer:

   ```bash
   python rage.py port:new payment_gateway
   ```

   Implement the protocol in `application/ports/payment_gateway_port.py` (e.g. `charge(amount, currency, idempotency_key) -> Result[Payment, str]`).

2. **Create a mock adapter** for development and tests:

   - Implement the same port in `infrastructure/outgoing/` (e.g. `mock_payment_gateway.py`) that returns success or configurable failure.
   - Register it in `kernel/container.py` as the implementation of `PaymentGatewayPort`.

3. **Use the port in a use case** (e.g. `PlaceOrderUseCase`):

   - Inject `PaymentGatewayPort` in the constructor.
   - Call `payment_gateway.charge(...)` and handle `Result` (e.g. emit `OrderPaid` or `PaymentFailed`).

4. **Later, add a real adapter** (e.g. Stripe):

   - Create `infrastructure/outgoing/stripe_payment_adapter.py` implementing `PaymentGatewayPort` with HTTP calls to Stripe.
   - In the kernel, switch the binding from the mock to the Stripe adapter (e.g. via config or env).

**Outcome:** Payment logic lives in the application layer; swapping mock for Stripe (or another provider) does not require changes in domain or use cases.

---

## Use Case 4: Replace TXT Storage with a Real Database

**Goal:** Keep domain and use cases unchanged while persisting to PostgreSQL (or another DB) instead of TXT files.

**Steps:**

1. **Keep the existing port** (e.g. `ProductRepositoryPort`). The interface (get, save, delete, find_by, etc.) does not change.

2. **Add a new adapter** in `infrastructure/outgoing/`:
   - e.g. `product_postgres_repository.py`
   - Implement `ProductRepositoryPort` using SQLAlchemy, psycopg2, or an async driver.
   - Map domain entities to/from tables; use the same entity types the use cases already use.

3. **In the kernel** (`container.py`):
   - Instantiate the Postgres repository (with connection settings from config/env).
   - Register it as the implementation of `ProductRepositoryPort` instead of `ProductTxtRepository`.

4. **Do not change:**
   - Domain entities (except maybe adding persistence concerns only in the adapter, e.g. optional `version` for optimistic locking).
   - Use cases: they still receive and return the same types and call the same port methods.

**Outcome:** Same behavior, different persistence. Tests can still use the TXT or an in-memory implementation of the same port.

---

## Use Case 5: Add a REST API Alongside the Console

**Goal:** Expose the same use cases via HTTP (e.g. FastAPI) while keeping the console for local or admin use.

**Steps:**

1. **Create an incoming REST adapter:**

   ```bash
   python rage.py incoming:new product --type rest
   ```

   This generates a stub (e.g. FastAPI router) in `infrastructure/incoming/`.

2. **Implement the REST handler** so it:
   - Builds the appropriate command or query from the request (e.g. JSON body → `CreateProductCommand`).
   - Calls the use case from the container (e.g. `container.get_create_product_use_case().execute(command)`).
   - Maps `Result` to HTTP status and body (e.g. `Ok` → 200/201, `Err` → 400/404/500).

3. **Register the REST app** in the kernel or in a separate `main_api.py` that composes the same container and mounts the REST routes.

4. **Run both:**
   - Console: `python main.py`
   - API: `uvicorn main_api:app --reload` (or equivalent).

**Outcome:** One application layer, two entry points (console and REST). Business rules stay in use cases; adapters only translate input/output.

---

## Use Case 6: Run and Test with Mocks, Then Switch to Real Infrastructure

**Goal:** Develop and test without external services; enable production services via configuration.

**Steps:**

1. **Development / CI:**
   - In `container.py`, wire ports to core mocks or project mocks:
     - `TxtFileRepository` or project-specific TXT adapters for repositories.
     - `MockHttpClient`, `InMemoryQueue`, `MockScheduler`, etc.
   - Use `ClockPort` and `RngPort` implementations that are deterministic (e.g. fixed time and seed in tests).

2. **Tests:**
   - Unit tests inject mocks (or in-memory implementations) into use cases; no network, no DB.
   - Optionally run integration tests against real TXT files or a test DB if you added a DB adapter.

3. **Production:**
   - In the kernel, read config (env vars, config file) and:
     - Instantiate real adapters (PostgreSQL, Redis, SQS, Stripe, etc.).
     - Register them as the implementations of the same ports.
   - Domain and use case code remain unchanged.

**Outcome:** Same codebase runs in dev (mocks), CI (mocks or test DB), and production (real infra). Dependency rules (domain/application → core only, infrastructure implements ports) make the switch explicit and safe.

---

## Use Case 7: Real Example — Inventory Adjustment

The **`inventory_adjustment`** project in this repository is a full example built with rage_business_core and the toolkit.

**Business rule:** When a worker adjusts inventory:
- **Outside blackout period:** Update the external API immediately and emit `InventoryAdjusted`.
- **During blackout period:** Save a pending delta, notify the UI, and emit `DeltaSaved`. A cron job runs when blackout ends and processes pending deltas (`ProcessPendingDeltasUseCase`), then emits `DeltasProcessed`.

**What it demonstrates:**

| Aspect | Implementation |
|--------|----------------|
| Domain | Entities: `InventoryItem`, `PendingDelta`, `BlackoutPeriod`; events: `InventoryAdjusted`, `DeltaSaved`, `DeltasProcessed`, `AdjustmentFailed`. |
| Application | Use cases: `AdjustInventoryUseCase`, `VerifyBlackoutPeriodUseCase`, `ProcessPendingDeltasUseCase`; ports: `InventoryApiPort`, `DeltaRepositoryPort`, `NotificationPort`, `BlackoutConfigPort`. |
| Infrastructure | TXT file repositories, console notification adapter, config via ports. |
| Kernel | `container.py` wires use cases to adapters; `main.py` runs the console menu. |

**How to run:**

```bash
cd inventory_adjustment
python main.py          # Interactive console
python example_usage.py  # Script examples
python tests/run_tests.py  # or pytest tests/ -v
```

**Useful reference:** See `inventory_adjustment/README.md` and `inventory_adjustment/docs/` for tutorials (architecture, replacing TXT with DB, adding REST, cron, testing, deployment).

---

## Summary

| Use Case | Main idea |
|----------|-----------|
| 1. New project + full feature | `project:init` → `feature:new` → run and test with console + TXT. |
| 2. New entity/use case | `entity:new`, `event:new`, `port:new`, `command:new`, `use_case:new`, `adapter:new`, `incoming:new` (or `feature:new` for all-in-one). |
| 3. New port + adapter | Define port, add mock adapter, use in use case; later add real adapter and swap in kernel. |
| 4. TXT → database | New adapter implementing same repository port; switch binding in kernel; domain/use cases unchanged. |
| 5. REST alongside console | `incoming:new --type rest`, implement handlers that call use cases, mount in app. |
| 6. Mocks vs real infra | Kernel wires mocks in dev/CI and real adapters in production; same domain and use cases. |
| 7. Inventory adjustment | Real project in repo: blackout logic, events, multiple use cases and ports. |

These use cases show how to go from zero to a running service, extend it, and swap infrastructure without changing core business logic.
