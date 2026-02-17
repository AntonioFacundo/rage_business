# Rage Business Core and Toolkit — Developer Documentation

Presentation document for the **Rage Business Core** framework and its **Toolkit** for scaffolding. It covers architecture, components, and diagrams to explain technical value in hiring or evaluation contexts.

---

## 1. Executive Summary

- **rage_business_core**: business-logic library with **clean architecture**, **zero external dependencies** (stdlib only), and **ports/adapters** to decouple domain from infrastructure.
- **rage_business_toolkit**: CLI that generates full projects based on the core (domain, application, infrastructure, tests, console) and provides commands to create entities, use cases, ports, and adapters.

Together they let you develop **business logic first** with mocks (TXT files, console, in-memory queues) and **swap later** to PostgreSQL, FastAPI, Redis, etc., without touching the domain.

---

## 2. Rage Business Core

### 2.1 Design Principles

| Principle | Description |
|-----------|-------------|
| **Zero external dependencies** | Stdlib only: `typing`, `dataclasses`, `datetime`, etc. |
| **Zero application code** | Only types, ports (interfaces), EventBus, RNG, and reusable base classes. |
| **Determinism** | `RngPort` and `ClockPort` enable replay and reproducible tests. |
| **Strict** | Domain and application use **ports** only; never concrete implementations. |

### 2.2 Module Structure

```
rage_business_core/
├── core_types/          # Result, Option, EventBase, ids, timestamp, Spec
├── interfaces/          # Ports (LoggerPort, ClockPort, RepositoryPort, etc.)
├── async_ports/         # Async versions of ports (cache, queue, http, repository)
├── bases/               # UseCaseBase, CommandBase, QueryBase, EntityBase, Middleware, Saga, etc.
├── rng/                 # DeterministicRng (RngPort implementation)
├── mocks/               # Mock implementations (TxtFileRepository, ConsoleRunner, etc.)
├── event_bus.py         # In-memory event bus
├── event_bridge.py      # EventBus → EventPublisherPort bridge (distributed)
├── errors.py            # CoreError
└── version.py           # CORE_VERSION
```

### 2.3 Diagram: Layers of an Application Using the Core

In a typical application, the **Core** is the foundation; the app defines domain and use cases that depend only on ports. Infrastructure implements those ports.

```mermaid
flowchart TB
    subgraph Platform["Platform (Infrastructure)"]
        REST[RestAdapter]
        Console[ConsoleAdapter]
        TxtRepo[TxtFileRepository]
        PostgresRepo[PostgreSQL Repository]
    end

    subgraph Kernel["Kernel (Composition)"]
        Container[Container / DI]
    end

    subgraph Application["Application (Use cases)"]
        UC1[CreateProductUseCase]
        UC2[ListProductsUseCase]
    end

    subgraph Domain["Domain (Entities, Events)"]
        Product[Product]
        ProductCreated[ProductCreated]
    end

    subgraph Core["rage_business_core"]
        Ports[Ports / Interfaces]
        Types[Result, Option, EventBase]
        EventBus[EventBus]
        Bases[UseCaseBase, CommandBase, etc.]
    end

    Domain --> Core
    Application --> Core
    Application --> Domain
    Kernel --> Application
    Kernel --> Platform
    Platform -.->|implements| Ports
    Container --> Kernel
```

### 2.4 Core Types (core_types)

| Type | Purpose |
|------|---------|
| **Result[T, E]** | `Ok(value)` \| `Err(error)` — no silent failures with `None`. |
| **Option[T]** | `Some(value)` \| `Nothing` — explicit optional values. |
| **EventBase** | Base for domain events (name, payload, metadata). |
| **ids** | `is_valid_id`, `require_valid_id` — ID validation. |
| **timestamp** | `utc_now()`, `to_iso8601()` — deterministic time via ClockPort. |
| **Spec** | Specifications for queries (filters, ordering, pagination). |

### 2.5 Ports (interfaces)

All ports are **Protocol** (contracts with no implementation in the core):

```mermaid
mindmap
  root((Ports))
    Basic infra
      LoggerPort
      ClockPort
      RngPort
      ProfilingPort
      FileStorePort
      ConfigPort
      HealthPort
    Persistence and events
      RepositoryPort
      UnitOfWorkPort
      EventPublisherPort
      IdGeneratorPort
    Communication
      HttpClientPort
      QueuePort
      WebSocketPort
      SchedulerPort
      NotificationPort
    Security
      AuthPort
    Cache
      CachePort
```

| Category | Ports |
|----------|--------|
| **Basic infrastructure** | LoggerPort, ClockPort, RngPort, ProfilingPort, FileStorePort, ConfigPort, HealthPort |
| **Persistence and events** | RepositoryPort, UnitOfWorkPort, EventPublisherPort, IdGeneratorPort |
| **Communication** | HttpClientPort, QueuePort, WebSocketPort, SchedulerPort, NotificationPort |
| **Security** | AuthPort |
| **Cache** | CachePort |

The core also exposes **async_ports** (AsyncCachePort, AsyncQueuePort, AsyncHttpClientPort, AsyncRepositoryPort) for async use cases.

### 2.6 Base Classes (bases/)

Base classes for clean-architecture and resilience patterns:

```mermaid
flowchart LR
    subgraph Bases
        UseCaseBase[UseCaseBase]
        AsyncUseCaseBase[AsyncUseCaseBase]
        CommandBase[CommandBase]
        QueryBase[QueryBase]
        EntityBase[EntityBase]
        Middleware[Middleware]
        SagaBase[SagaBase]
        QueryService[QueryService]
    end

    subgraph Middlewares
        AuthMiddleware[AuthMiddleware]
        RateLimitMiddleware[RateLimitMiddleware]
        RetryMiddleware[RetryMiddleware]
        CircuitBreakerMiddleware[CircuitBreakerMiddleware]
        IdempotencyMiddleware[IdempotencyMiddleware]
    end

    UseCaseBase --> CommandBase
    UseCaseBase --> QueryBase
    Middleware --> AuthMiddleware
    Middleware --> RateLimitMiddleware
    Middleware --> RetryMiddleware
    Middleware --> IdempotencyMiddleware
```

| Base | Purpose |
|------|---------|
| **UseCaseBase / AsyncUseCaseBase** | Logic orchestration; command validation; returns `Result`. |
| **CommandBase / QueryBase** | DTOs with optional `validate()` for commands and queries. |
| **EntityBase** | Base for domain entities (id, equality, etc.). |
| **Middleware / MiddlewarePipeline** | Chain of responsibility (auth, rate limit, retry, idempotency). |
| **SagaBase / SagaStep** | Distributed transactions / compensations. |
| **QueryService** | Query service with pagination and specifications. |

### 2.7 EventBus and EventBridge

- **EventBus**: in-memory bus for domain events (subscribe by type, emit, unsubscribe).
- **EventBridge**: subscribes the EventBus to specific event types and forwards each event to an **EventPublisherPort** (e.g. SQS, Kafka).

```mermaid
sequenceDiagram
    participant UC as Use Case
    participant Bus as EventBus
    participant Bridge as EventBridge
    participant Port as EventPublisherPort (SQS/Kafka)

    UC->>Bus: emit(OrderCreated)
    Bus->>Bus: notify subscribers
    Bus->>Bridge: handler(OrderCreated)
    Bridge->>Port: publish(event)
    Port->>Port: serialize & send
```

### 2.8 Deterministic RNG

`DeterministicRng` implements `RngPort` with a seed: same seed → same sequence. Useful for tests and scenario replay.

### 2.9 Included Mocks

To run a project without real infrastructure:

| Mock | Port implemented |
|------|-------------------|
| TxtFileRepository | RepositoryPort (TXT storage, JSON lines) |
| ConsoleRunner / ConsolePresenter | Console input/output |
| InMemoryQueue, InMemoryCache, InMemoryUnitOfWork | QueuePort, CachePort, UnitOfWorkPort |
| MockHttpClient, MockScheduler, MockWebSocket, MockNotification | HttpClientPort, SchedulerPort, WebSocketPort, NotificationPort |
| MockAuth, MockHealth, DictConfig | AuthPort, HealthPort, ConfigPort |
| LocalFileStore, FileLogger, ConsoleLogger | FileStorePort, LoggerPort |

---

## 3. Rage Business Toolkit

### 3.1 Purpose

- **CLI** and **scaffolding** for projects built on **rage_business_core**.
- Generates full projects with **clean architecture** and commands to add entities, use cases, ports, and adapters.
- Philosophy: **business logic first**, implementation later (TXT/console as mocks; then swap to DB, REST, etc.).

### 3.2 CLI Entry Point

```bash
python rage_business_toolkit/rage.py [--root PATH] [--force] <command> [arguments]
```

- `--root`, `-r`: project root (default: cwd or first parent containing `domain/` or `application/`).
- `--force`, `-f`: overwrite existing files.

### 3.3 Diagram: Toolkit Usage Flow

```mermaid
flowchart LR
    A[project:init name] --> B[Project with domain/, application/, infrastructure/, kernel/, tests/]
    B --> C[feature:new product]
    C --> D[Entity + events + ports + commands/queries + use cases + adapters + tests]
    D --> E[main.py + container updated]
    E --> F[Run main.py / tests]
    G[entity:new / use_case:new / port:new / ...] --> D
```

### 3.4 Main Commands

```mermaid
flowchart TB
    subgraph Scaffolding
        project_init["project:init [name]"]
        feature_new["feature:new <name>"]
    end

    subgraph Generators
        entity["entity:new"]
        value_object["value_object:new"]
        event["event:new"]
        command["command:new"]
        query["query:new"]
        use_case["use_case:new"]
        port["port:new"]
        adapter["adapter:new"]
        incoming["incoming:new"]
    end

    subgraph Utility
        list_entities["list:entities"]
        list_use_cases["list:use_cases"]
        list_ports["list:ports"]
        list_adapters["list:adapters"]
        doctor["doctor"]
    end

    project_init --> feature_new
    feature_new --> entity
    feature_new --> use_case
    feature_new --> port
    adapter --> repository
    adapter --> cache
    adapter --> http
    incoming --> console
    incoming --> rest
    incoming --> websocket
```

| Command | Description |
|---------|-------------|
| **project:init [name]** | Creates full layout: domain/, application/, infrastructure/, kernel/, tests/, data/, docs/, main.py, pyproject.toml, etc. |
| **feature:new \<name\>** | Generates a **full feature**: entity, event, port, command, queries (list/get), use cases (create, list, get), outgoing adapter (TXT), incoming adapter (console), unit tests; updates container and main.py. |
| **entity:new**, **value_object:new**, **event:new** | Create artifacts in domain/entities, value_objects, events. |
| **command:new**, **query:new**, **use_case:new**, **port:new** | Create DTOs, use cases, and ports in application/. |
| **adapter:new [--type]** | Outgoing adapter: `repository` (default), `cache`, `http`, `queue`, `scheduler`. |
| **incoming:new [--type]** | Incoming adapter: `console` (default), `rest`, `websocket`, `cron`. |
| **list:entities**, **list:use_cases**, **list:ports**, **list:adapters** | List project artifacts. |
| **doctor** | Check project health (ports without adapter, use cases without tests, etc.). |

### 3.5 Generated Project Layout (project:init)

```
./
├── domain/
│   ├── entities/
│   ├── value_objects/
│   └── events/
├── application/
│   ├── use_cases/
│   ├── commands/
│   ├── queries/
│   └── ports/
├── infrastructure/
│   ├── incoming/     # Console, REST, WebSocket, Cron
│   └── outgoing/     # TXT repos, HTTP mock, queues, scheduler
├── kernel/
│   └── container.py  # Dependency injection
├── tests/
│   ├── unit/
│   └── integration/
├── data/             # TXT storage (JSON lines)
├── docs/
├── main.py
├── example_usage.py
├── pyproject.toml
├── .gitignore
└── .env.example
```

### 3.6 Diagram: Core ↔ Toolkit ↔ Project Relationship

```mermaid
flowchart TB
    subgraph Toolkit["rage_business_toolkit"]
        CLI[rage.py CLI]
        Scaffold[Scaffolding]
        CLI --> Scaffold
    end

    subgraph Core["rage_business_core"]
        Ports[Ports]
        Types[Types]
        Bases[Bases]
        EventBus[EventBus]
        Mocks[Mocks]
    end

    subgraph Project["Generated project"]
        Domain[domain/]
        App[application/]
        Infra[infrastructure/]
        Kernel[kernel/]
    end

    Scaffold --> Project
    Project --> Core
    Toolkit --> Core
```

The **Toolkit** generates code that **imports and uses** only the **Core** (ports, types, bases, EventBus, mocks). The project **Kernel** injects implementations (mocks or real) of those ports.

---

## 4. Dependency Rules

```mermaid
flowchart LR
    subgraph Domain
        E[Entities]
        EV[Events]
    end

    subgraph Application
        UC[Use Cases]
        P[Ports]
    end

    subgraph Platform
        Adapters[Adapters]
    end

    subgraph Core
        RBC[rage_business_core]
    end

    E --> RBC
    EV --> RBC
    UC --> RBC
    UC --> E
    UC --> P
    P --> RBC
    Adapters --> P
    Adapters -.->|external libs| Ext[SQLAlchemy, Redis, FastAPI, ...]
```

- **Domain / Application**: import only from **rage_business_core** (types, ports, EventBus, bases).
- **Platform (infrastructure)**: implements ports using external libraries.
- **Kernel**: the only place where which implementation of each port is injected is decided.

---

## 5. Summary for Interview or Proposal

- **Core**: business-logic framework with no external dependencies, functional types (Result, Option), ports for all infrastructure, EventBus, deterministic RNG, and base classes (use cases, commands, queries, middlewares, sagas). Enables deterministic tests and infrastructure swap without touching the domain.
- **Toolkit**: CLI that generates projects with clean architecture and a **feature:new** command that generates an end-to-end feature (entity → use cases → adapters → tests) and keeps the project aligned with the Core.
- **Diagrams**: this document uses Mermaid diagrams (layers, ports, event flow, Toolkit flow, dependencies) to explain the architecture visually in presentations or interviews.

A **one-page summary** (overview + single diagram) can be created next for attaching to a CV or commercial proposal if needed.
