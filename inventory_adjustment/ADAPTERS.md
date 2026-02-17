# Adapters Implementation Guide

## Current State

All adapters use **mock implementations** (TXT files + console). Replace with real implementations when ready.

## Outgoing Adapters (infrastructure/outgoing/)

### 1. InventoryApiAdapter (`inventory_api_adapter.py`)
- **Current**: TXT file mock (`data/inventory_items.txt`)
- **Status**: MOCK
- **Replace with**: httpx/requests calling real inventory API
- **Tutorial**: See `docs/tutorial_03_replacing_console_with_rest.md`

### 2. TxtFileDeltaRepository (`delta_repository_adapter.py`)
- **Current**: TXT file storage (`data/pending_deltas.txt`)
- **Status**: MOCK
- **Replace with**: SQLAlchemy, Django ORM, MongoDB
- **Tutorial**: See `docs/tutorial_02_replacing_txt_with_database.md`

### 3. ConsoleNotificationAdapter (`notification_adapter.py`)
- **Current**: Prints to console
- **Status**: MOCK
- **Replace with**: WebSocket, Server-Sent Events (SSE), push notifications
- **Tutorial**: See `docs/docs/tutorial_04_adding_websockets.md`

### 4. InMemoryBlackoutConfigAdapter (`blackout_config_adapter.py`)
- **Current**: In-memory configuration (default 10 PM - 6 AM)
- **Status**: MOCK
- **Replace with**: Config file (JSON/YAML), database, environment variables

### 5. RealClockAdapter / FixedClockAdapter (`clock_adapter.py`)
- **Current**: System clock (real) / fixed clock (testing)
- **Status**: PRODUCTION READY
- **RealClockAdapter**: Keep for production
- **FixedClockAdapter**: Use for tests and replay

## Incoming Adapters (infrastructure/incoming/)

### 1. Console Runner (`../main.py`)
- **Current**: Interactive console menu
- **Status**: MOCK (for development/testing)
- **Replace with**: FastAPI REST API
- **Tutorial**: See `docs/tutorial_03_replacing_console_with_rest.md`

### 2. REST API (`rest_api.py`)
- **Current**: Stub (commented code)
- **Status**: NOT IMPLEMENTED
- **Implement with**: FastAPI or Flask

### 3. Cron Scheduler (`cron_scheduler.py`)
- **Current**: Stub (commented code)
- **Status**: NOT IMPLEMENTED
- **Implement with**: apscheduler, celery beat
- **Tutorial**: See `docs/tutorial_06_adding_cron_jobs.md`

## How to Replace an Adapter

### Step 1: Create New Adapter

Create a new file in `infrastructure/outgoing/` that implements the same port interface.

### Step 2: Update Container

Change ONE line in `kernel/container.py`:

```python
# Before:
self._delta_repo = TxtFileDeltaRepository()

# After:
from infrastructure.outgoing.sqlalchemy_delta_repository import SQLAlchemyDeltaRepository
self._delta_repo = SQLAlchemyDeltaRepository(session=db_session)
```

### Step 3: Test

Run the same unit tests. Business logic is unchanged.

```bash
python tests/run_tests.py
```

## Adapter Replacement Checklist

- [ ] InventoryApiAdapter -> httpx/requests (real API)
- [ ] TxtFileDeltaRepository -> SQLAlchemy/Django ORM
- [ ] ConsoleNotificationAdapter -> WebSocket/SSE
- [ ] InMemoryBlackoutConfigAdapter -> Config file or DB
- [ ] Console runner -> FastAPI REST API
- [ ] Manual delta processing -> apscheduler cron job
