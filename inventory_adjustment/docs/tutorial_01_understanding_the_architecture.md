# Tutorial 01: Understanding the Architecture

## Overview

This project follows **Clean Architecture** (also known as Hexagonal Architecture or Ports & Adapters). The goal is to keep business logic independent from infrastructure decisions.

## The Layers

```
domain/          <- Pure business logic. No imports from outside.
application/     <- Use cases, commands, queries, ports. Only imports domain.
infrastructure/        <- Adapters (real implementations). Imports everything.
kernel/          <- Wires everything together. Composition root.
```

### domain/ (Inner Layer)

Contains entities, value objects, and domain events. **Zero dependencies** on anything external.

- `entities/` - Business objects with identity (have an `id` field)
- `value_objects/` - Immutable objects compared by value (no `id`)
- `events/` - Things that happened in the domain

**Rule**: domain/ NEVER imports from application/, infrastructure/, or kernel/.

### application/ (Middle Layer)

Contains use cases (business operations) and their contracts (ports).

- `use_cases/` - Business operations (CreateUser, ProcessOrder, etc.)
- `commands/` - Input DTOs for write operations (validated before execution)
- `queries/` - Input DTOs for read operations (pagination, filters)
- `ports/` - Interfaces (Protocol classes) that define what the use case NEEDS

**Rule**: application/ only imports from domain/ and ports (never concrete implementations).

### infrastructure/ (Outer Layer)

Contains concrete implementations of the ports.

- `outgoing/` - Implementations for external services (DB, cache, API, queue)
- `incoming/` - Entry points (REST API, console, WebSocket, cron)

**Rule**: infrastructure/ implements ports. It's the ONLY place where real libraries (SQLAlchemy, FastAPI, Redis, etc.) are imported.

### kernel/ (Assembly)

The composition root. Wires ports to adapters and creates use cases.

- `container.py` - Dependency injection container

**Rule**: kernel/ is the only place that knows about ALL layers. It decides which adapter implements which port.

## The Flow

```
User Input -> Incoming Adapter -> Use Case -> Port -> Outgoing Adapter -> External Service
                (console)         (logic)   (interface)  (implementation)    (DB/API/etc)
```

1. User interacts with an **incoming adapter** (console menu, REST endpoint, etc.)
2. The adapter creates a **command/query** and calls a **use case**
3. The use case contains **business logic** and calls **ports** (interfaces)
4. The **kernel** has wired each port to a concrete **outgoing adapter**
5. The adapter interacts with the **external service** (DB, API, queue, etc.)

## Why This Matters

- **Test without infrastructure**: Replace DB with TXT files, API with mocks
- **Swap implementations**: Change from PostgreSQL to MongoDB by replacing ONE adapter
- **Parallel development**: Team members can work on different adapters simultaneously
- **Business logic first**: Write and validate logic before choosing technologies

## Current State

Right now, the project uses:
- **TXT files** as database (JSON lines in `data/` folder)
- **Console** as presentation (interactive menu)

Follow the next tutorials to replace these with real implementations.
