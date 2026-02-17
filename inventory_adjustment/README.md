# Inventory Adjustment System

Internal store app for workers to adjust inventory, with blackout periods and async delta processing.

## Quick Start

```bash
cd inventory_adjustment

# Interactive console (menu-driven)
python main.py

# Script with examples (non-interactive)
python example_usage.py

# Run unit tests
python tests/run_tests.py
```

## Description

When a user attempts to adjust inventory (e.g. from 5 to 10):

1. **Verify blackout period** (configurable, e.g. 10 PM - 6 AM)
2. **If NOT in blackout**: Update external API directly
3. **If IN blackout**: Save delta in DB, notify UI, and a cron job processes deltas when blackout ends

## Architecture

- **Domain**: `InventoryItem`, `PendingDelta`, `BlackoutPeriod`, events
- **Application**: Use cases (`AdjustInventory`, `ProcessPendingDeltas`, `VerifyBlackoutPeriod`)
- **Infrastructure**: Adapters (TXT files for storage, console for notifications)
- **Kernel**: Composition root (`container.py`)

## Data Storage

Data is stored as TXT files (JSON lines) in `data/`:

```
data/inventory_items.txt    # Inventory items
data/pending_deltas.txt     # Pending deltas (saved during blackout)
```

## Use Cases

### AdjustInventoryUseCase
- Takes `AdjustInventoryCommand` (item_id, current_quantity, new_quantity)
- If NOT blackout -> update API -> emit `InventoryAdjusted`
- If blackout -> save delta -> notify UI -> emit `DeltaSaved`

### ProcessPendingDeltasUseCase
- Run by cron when blackout ends
- Processes deltas one by one
- Emits `DeltasProcessed` with counts

### VerifyBlackoutPeriodUseCase
- Checks if current time is in blackout period
- Supports periods spanning midnight (e.g. 10 PM - 6 AM)

## Events

- **InventoryAdjusted**: Adjustment applied directly
- **DeltaSaved**: Delta saved during blackout
- **DeltasProcessed**: Cron processed deltas
- **AdjustmentFailed**: Update failed

## Ports (Interfaces)

| Port | Current Adapter | Production Replacement |
|------|----------------|----------------------|
| InventoryApiPort | TXT file mock | httpx/requests (real API) |
| DeltaRepositoryPort | TXT file | SQLAlchemy/Django ORM |
| NotificationPort | Console print | WebSocket/SSE |
| BlackoutConfigPort | In-memory | Config file/DB |
| ClockPort | System clock | (keep for production) |

## Tests

```bash
cd inventory_adjustment
python tests/run_tests.py
```

### Test Cases

1. Adjust outside blackout -> updates API directly
2. Adjust during blackout -> saves delta and notifies UI
3. API update error -> emits `AdjustmentFailed`
4. Save delta error -> emits `AdjustmentFailed`
5. Process deltas success -> processes one by one
6. Process deltas with errors -> counts processed and failed
7. Process during blackout -> rejects operation
8. Verify blackout -> several cases (inside, outside, spans midnight)

## Next Steps

See `ADAPTERS.md` for instructions on replacing mock adapters with real implementations.
See `docs/` for full tutorials on:
- Replacing TXT files with a database
- Adding REST API (FastAPI)
- Adding WebSocket notifications
- Adding SQS/RabbitMQ queues
- Adding cron job scheduling
