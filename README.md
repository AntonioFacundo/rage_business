# Rage Business Framework

Clean-architecture business logic framework for Python: **rage_business_core** (library) and **rage_business_toolkit** (CLI and scaffolding). Build domain-first applications with ports and adapters, then swap TXT/console mocks for PostgreSQL, FastAPI, Redis, and more without touching the domain.

- **Zero external dependencies** in the core (stdlib only).
- **Ports and adapters**: domain and application depend only on interfaces; infrastructure is pluggable.
- **Scaffolding**: generate full projects and features (entities, use cases, adapters, tests) from the CLI.

---

## Requirements

- **Python 3.10+**
- No pip dependencies for **rage_business_core** (stdlib only).
- **rage_business_toolkit** runs from source; optional: `pytest` for running tests.

---

## Quick Start

From the repository root:

```bash
# Create a new project
python rage.py project:init my_app
cd my_app

# Generate a complete feature (entity + use cases + adapters + tests)
python ../rage.py feature:new product

# Run the interactive console
python main.py

# Run tests
python -m pytest tests/unit/ -v
```

You get a runnable app with one feature (e.g. product CRUD) using TXT-file storage and a console UI. No database or API required to start.

---

## Repository Structure

```
.
├── rage_business_core/     # Core library (types, ports, EventBus, bases, mocks)
├── rage_business_toolkit/  # CLI and code generators (rage.py)
├── rage.py                 # Launcher for the CLI (run from repo root)
├── docs/                   # Documentation
│   ├── RAGE_BUSINESS_CORE_Y_TOOLKIT.md   # Architecture and diagrams
│   └── USE_CASES.md                       # Concrete use cases
├── inventory_adjustment/   # Example project (blackout periods, deltas, events)
└── README.md
```

- **rage_business_core**: types (`Result`, `Option`, `EventBase`), ports (e.g. `RepositoryPort`, `ClockPort`), base classes (`UseCaseBase`, `CommandBase`, `QueryBase`), `EventBus`, deterministic RNG, and mock implementations (TXT repo, console, in-memory queue/cache).
- **rage_business_toolkit**: `rage.py` CLI with `project:init`, `feature:new`, `entity:new`, `use_case:new`, `port:new`, `adapter:new`, `incoming:new`, `list:*`, `doctor`, etc.
- **inventory_adjustment**: full example with use cases, events, and multiple ports/adapters.

---

## Documentation

| Document | Description |
|----------|-------------|
| [RAGE_BUSINESS_CORE_Y_TOOLKIT.md](docs/RAGE_BUSINESS_CORE_Y_TOOLKIT.md) | Architecture, core types, ports, bases, EventBus, toolkit commands, and Mermaid diagrams. |
| [USE_CASES.md](docs/USE_CASES.md) | Step-by-step use cases: new project, new feature, new port/adapter, replace TXT with DB, add REST, mocks vs production, and the inventory_adjustment example. |
| [rage_business_core/README.md](rage_business_core/README.md) | Core module: structure, usage, tests. |
| [rage_business_toolkit/README.md](rage_business_toolkit/README.md) | Toolkit: philosophy, commands, project layout. |
| [rage_business_toolkit/CLI.md](rage_business_toolkit/CLI.md) | CLI reference: options and all commands. |
| [inventory_adjustment/README.md](inventory_adjustment/README.md) | Example project overview and how to run it. |
| [inventory_adjustment/docs/](inventory_adjustment/docs/) | Tutorials: architecture, DB replacement, REST, WebSockets, queues, cron, testing, deployment. |

---

## Example Project: inventory_adjustment

Internal store app: workers adjust inventory; during a configurable blackout period, changes are stored as pending deltas and processed by a cron job when the blackout ends.

```bash
cd inventory_adjustment
python main.py           # Interactive console
python example_usage.py  # Script examples
python -m pytest tests/ -v
```

See [inventory_adjustment/README.md](inventory_adjustment/README.md) for architecture, ports, and events.

---

## Running Core Tests

```bash
# From repo root
python rage_business_core/run_tests.py

# Or with pytest
pip install pytest
python -m pytest rage_business_core/tests/ -v
```

---

## License

See [LICENSE](LICENSE) in this repository, if present; otherwise the project is provided as-is.
