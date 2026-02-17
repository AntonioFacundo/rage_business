# Rage Business Toolkit

CLI and scaffolding for projects built on **rage_business_core**. Generates complete business projects with clean architecture.

**Requires:** rage_business_core (sibling folder or installed).

## Philosophy

Generate complete projects **without choosing infrastructure**:
- Business logic first, implementation later
- TXT files as mock database (JSON lines)
- Console as mock presentation layer
- Swap to real implementations when ready (PostgreSQL, FastAPI, Redis, etc.)

## Quick Start

```bash
# Initialize a new project
python rage_business_toolkit/rage.py project:init my_inventory

# Generate a complete feature (entity + use cases + adapter + console + test)
cd my_inventory
python ../rage_business_toolkit/rage.py feature:new product

# Run the interactive console
python main.py

# Run tests
python tests/unit/test_product.py
```

## Commands

### Scaffolding

| Command | Description |
|---------|-------------|
| `project:init [name]` | Scaffold full project (domain/, application/, infrastructure/, kernel/, tests/, data/, docs/) |
| `feature:new <name>` | **Generate complete feature** (entity + port + command + query + use cases + adapter + console + event + test) |

### Individual Generators

| Command | Description |
|---------|-------------|
| `entity:new <name>` | Create domain entity in `domain/entities/` |
| `value_object:new <name>` | Create domain value object in `domain/value_objects/` |
| `event:new <name>` | Create domain event in `domain/events/` |
| `command:new <name>` | Create command DTO in `application/commands/` |
| `query:new <name>` | Create query DTO in `application/queries/` |
| `use_case:new <name>` | Create use case in `application/use_cases/` |
| `port:new <name>` | Create port (interface) in `application/ports/` |
| `adapter:new <name> [--type]` | Create outgoing adapter in `infrastructure/outgoing/` |
| `incoming:new <name> [--type]` | Create incoming adapter in `infrastructure/incoming/` |

### Utility Commands

| Command | Description |
|---------|-------------|
| `list:entities` | List domain entities |
| `list:use_cases` | List use cases |
| `list:ports` | List ports (interfaces) |
| `list:adapters` | List adapters (incoming + outgoing) |
| `doctor` | Check project health (missing tests, adapters, etc.) |

### Adapter Types

**Outgoing** (`adapter:new <name> --type <type>`):
- `repository` (default) - TXT file repository
- `cache` - In-memory cache
- `http` - Mock HTTP client
- `queue` - In-memory queue
- `scheduler` - Mock scheduler

**Incoming** (`incoming:new <name> --type <type>`):
- `console` (default) - Interactive console menu
- `rest` - FastAPI REST stub
- `websocket` - WebSocket stub
- `cron` - Cron scheduler stub

## Global Options

- `--root`, `-r` - Project root (default: cwd or parent containing domain/)
- `--force`, `-f` - Overwrite existing files

## Project Layout (after project:init)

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
│   ├── incoming/     # Console menus, REST stubs, etc.
│   └── outgoing/     # TXT repos, mock HTTP clients, etc.
├── kernel/
│   └── container.py  # Dependency injection
├── tests/
│   ├── unit/
│   └── integration/
├── data/             # TXT file storage (JSON lines)
├── docs/             # Project docs and tutorials (owned by the project)
├── main.py           # Interactive console runner
├── example_usage.py  # Script examples
├── pyproject.toml
├── .gitignore
└── .env.example
```

## Project docs and tutorials

The toolkit is **external** (plugin). All project-related docs and tutorials live **inside each project**, in its `docs/` folder. When you run `project:init`, the project gets an empty `docs/`; add or copy tutorials there. The framework and toolkit do not ship project docs—each project owns its documentation.
