#!/usr/bin/env python3
"""
Rage Business CLI: scaffold and generate projects using rage_business_core.

Usage:
    python rage.py project:init [project_name]
    python rage.py feature:new <name>
    python rage.py entity:new <name>
    python rage.py use_case:new <name>
    python rage.py command:new <name>
    python rage.py query:new <name>
    python rage.py event:new <name>
    python rage.py saga:new <name>
    python rage.py service:new <name>
    python rage.py port:new <name>
    python rage.py value_object:new <name>
    python rage.py adapter:new <name> [--type repository|cache|http|queue|scheduler]
    python rage.py incoming:new <name> [--type console|rest|websocket|cron]
    python rage.py test:new <use_case_name>
    python rage.py list:entities | list:use_cases | list:ports | list:adapters
    python rage.py doctor

Run from project root (where domain/, application/, etc. live) or use --root.
"""

import argparse
import os
import re
import sys
from pathlib import Path


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def die(message: str) -> None:
    """Exit with error message."""
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)


def ensure_dir(path: str) -> None:
    """Create directory if it does not exist."""
    os.makedirs(path, exist_ok=True)


def write_file(path: str, content: str, force: bool = False) -> None:
    """Write file. Fail if exists and not --force."""
    if os.path.exists(path) and not force:
        die(f"file exists: {path} (use --force to overwrite)")
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"  created: {os.path.relpath(path)}")


def to_class_name(value: str) -> str:
    """Convert slug to PascalCase class name."""
    tokens = re.split(r"[^a-zA-Z0-9]+", value)
    tokens = [t for t in tokens if t]
    return "".join(t[0].upper() + t[1:].lower() for t in tokens)


def to_snake(value: str) -> str:
    """Convert to snake_case."""
    s = re.sub(r"[^a-zA-Z0-9]+", "_", value).strip("_")
    return "_".join(s.lower().split())


def to_plural(value: str) -> str:
    """Naive plural: add 's' unless it already ends with 's'."""
    if value.endswith("s"):
        return value + "es"
    return value + "s"


def project_root(root: str) -> str:
    """Resolve and validate project root."""
    path = os.path.abspath(root)
    if not os.path.isdir(path):
        die(f"not a directory: {path}")
    return path


def find_project_root(start: str) -> str:
    """Find project root by looking for domain/ or application/."""
    current = os.path.abspath(start)
    for _ in range(10):
        if os.path.isdir(os.path.join(current, "domain")):
            return current
        if os.path.isdir(os.path.join(current, "application")):
            return current
        parent = os.path.dirname(current)
        if parent == current:
            break
        current = parent
    return os.path.abspath(start)


def list_py_files(directory: str) -> list:
    """List .py files in a directory (non-recursive, skip __init__)."""
    if not os.path.isdir(directory):
        return []
    return sorted([
        f[:-3] for f in os.listdir(directory)
        if f.endswith(".py") and f != "__init__.py"
    ])


# ---------------------------------------------------------------------------
# project:init
# ---------------------------------------------------------------------------

def cmd_project_init(args: argparse.Namespace) -> None:
    """Scaffold a new project with domain, application, infrastructure, kernel."""
    base = project_root(args.root)
    name = args.name or "my_app"
    force = getattr(args, "force", False)

    if name and name != "my_app":
        root = os.path.join(base, name)
        ensure_dir(root)
    else:
        root = base

    snake_name = to_snake(name)
    class_name = to_class_name(name)

    dirs = [
        os.path.join(root, "domain", "entities"),
        os.path.join(root, "domain", "value_objects"),
        os.path.join(root, "domain", "events"),
        os.path.join(root, "domain", "services"),
        os.path.join(root, "application", "use_cases"),
        os.path.join(root, "application", "commands"),
        os.path.join(root, "application", "queries"),
        os.path.join(root, "application", "ports"),
        os.path.join(root, "application", "sagas"),
        os.path.join(root, "infrastructure", "incoming"),
        os.path.join(root, "infrastructure", "outgoing"),
        os.path.join(root, "kernel"),
        os.path.join(root, "tests", "unit"),
        os.path.join(root, "tests", "integration"),
        os.path.join(root, "data"),
        os.path.join(root, "docs"),
    ]
    for d in dirs:
        ensure_dir(d)

    # __init__.py files
    write_file(os.path.join(root, "domain", "__init__.py"),
               '"""Domain layer: entities, value objects, events. No external deps."""\n', force)
    write_file(os.path.join(root, "domain", "entities", "__init__.py"), "", force)
    write_file(os.path.join(root, "domain", "value_objects", "__init__.py"), "", force)
    write_file(os.path.join(root, "domain", "events", "__init__.py"), "", force)
    write_file(os.path.join(root, "domain", "services", "__init__.py"), "", force)

    write_file(os.path.join(root, "application", "__init__.py"),
               '"""Application layer: use cases, commands, queries. Deps: domain + ports."""\n', force)
    write_file(os.path.join(root, "application", "use_cases", "__init__.py"), "", force)
    write_file(os.path.join(root, "application", "commands", "__init__.py"), "", force)
    write_file(os.path.join(root, "application", "queries", "__init__.py"), "", force)
    write_file(os.path.join(root, "application", "ports", "__init__.py"), "", force)
    write_file(os.path.join(root, "application", "sagas", "__init__.py"), "", force)

    write_file(os.path.join(root, "infrastructure", "__init__.py"),
               '"""Infrastructure adapters: incoming (REST/CLI/cron), outgoing (DB/cache/API)."""\n', force)
    write_file(os.path.join(root, "infrastructure", "incoming", "__init__.py"),
               '"""Incoming adapters: REST, CLI, WebSocket, cron workers."""\n', force)
    write_file(os.path.join(root, "infrastructure", "outgoing", "__init__.py"),
               '"""Outgoing adapters: persistence, cache, external APIs."""\n', force)

    write_file(os.path.join(root, "kernel", "__init__.py"),
               '"""Kernel: wires ports to adapters, builds use cases."""\n', force)

    write_file(os.path.join(root, "tests", "__init__.py"),
               '"""Tests: unit (mocks), integration (real adapters)."""\n', force)
    write_file(os.path.join(root, "tests", "unit", "__init__.py"), "", force)
    write_file(os.path.join(root, "tests", "integration", "__init__.py"), "", force)

    # kernel/container.py
    container_content = f'''"""Composition root: wire ports to adapters, create use cases."""

import os
import sys
from pathlib import Path

# Ensure project root is in path
_project_root = str(Path(__file__).parent.parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)


# Core infrastructure
from rage_business_core.event_bus import EventBus
from rage_business_core.interfaces.clock_port import ClockPort
from rage_business_core.interfaces.id_generator_port import IdGeneratorPort


class Container:
    """Dependency injection container. Wires ports to adapters.

    Add your use cases, ports, and adapters here.
    The container is the ONLY place where concrete implementations are chosen.
    """

    def __init__(self, clock: ClockPort = None, id_generator: IdGeneratorPort = None):
        """Initialize container with configuration."""
        self._event_bus = EventBus()
        self._clock = clock or self._create_default_clock()
        self._id_generator = id_generator or self._create_default_id_generator()

        # Register adapters and use cases below.
        # Example:
        # from rage_business_core.mocks import TxtFileRepository
        # from domain.entities.product import Product
        # self._product_repo = TxtFileRepository("data/products.txt", Product)

    def _create_default_clock(self) -> ClockPort:
        from datetime import datetime, timezone

        class DefaultClock:
            def now_utc(self) -> datetime:
                return datetime.now(timezone.utc)

        return DefaultClock()

    def _create_default_id_generator(self) -> IdGeneratorPort:
        import uuid

        class DefaultIdGenerator:
            def generate(self) -> str:
                return str(uuid.uuid4())[:8]

        return DefaultIdGenerator()

    def get_event_bus(self) -> EventBus:
        return self._event_bus

    def get_clock(self) -> ClockPort:
        return self._clock

    def get_id_generator(self) -> IdGeneratorPort:
        return self._id_generator


# Global container
_container = None


def get_container() -> Container:
    global _container
    if _container is None:
        _container = Container()
    return _container


def set_container(container: Container):
    global _container
    _container = container
'''
    write_file(os.path.join(root, "kernel", "container.py"), container_content, force)

    # main.py (console runner)
    main_content = f'''#!/usr/bin/env python3
"""{class_name} - Interactive Console Runner.

Run this to test business logic through the console.
Replace with FastAPI, Flask, etc. when ready for production.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
sys.path.insert(0, str(Path(__file__).parent))

from rage_business_core.mocks.console_runner import ConsoleRunner
from kernel.container import get_container


def main():
    container = get_container()
    runner = ConsoleRunner("{class_name}")

    # Register actions here. Example:
    # runner.register_action("Create product", lambda: create_product_flow(container))
    # runner.register_action("List products", lambda: list_products_flow(container))

    runner.register_action(
        "About",
        lambda: runner.presenter.info("{class_name} - Built with Rage Business Framework"),
    )

    runner.run()


if __name__ == "__main__":
    main()
'''
    write_file(os.path.join(root, "main.py"), main_content, force)

    # example_usage.py (script mode)
    example_content = f'''#!/usr/bin/env python3
"""{class_name} - Example Usage Script.

Non-interactive script that demonstrates use cases.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
sys.path.insert(0, str(Path(__file__).parent))

from kernel.container import get_container


def main():
    container = get_container()
    print("=" * 50)
    print(f"  {class_name} - Example Usage")
    print("=" * 50)

    # Add use case demonstrations here.
    # Example:
    # use_case = container.get_create_product_use_case()
    # result = use_case.execute(CreateProductCommand(name="Widget", price=9.99))
    # print(f"Result: {{result}}")

    print("\\n  No use cases configured yet.")
    print("  Run: python rage.py feature:new <name> to add features.")
    print()


if __name__ == "__main__":
    main()
'''
    write_file(os.path.join(root, "example_usage.py"), example_content, force)

    # pyproject.toml
    pyproject_content = f'''[project]
name = "{snake_name}"
version = "0.1.0"
description = "{class_name} - Built with Rage Business Framework"
requires-python = ">=3.10"
dependencies = []

[project.optional-dependencies]
dev = ["pytest>=7.0"]

[tool.pytest.ini_options]
testpaths = ["tests"]
'''
    write_file(os.path.join(root, "pyproject.toml"), pyproject_content, force)

    # .gitignore
    gitignore_content = '''__pycache__/
*.py[cod]
*.egg-info/
dist/
build/
.env
.venv/
venv/
*.egg
.pytest_cache/
'''
    write_file(os.path.join(root, ".gitignore"), gitignore_content, force)

    # .env.example
    env_content = '''# Environment configuration
# Copy to .env and fill in values

# DATABASE_URL=postgresql://user:pass@localhost:5432/dbname
# REDIS_URL=redis://localhost:6379/0
# API_KEY=your-api-key
# SECRET_KEY=your-secret-key
'''
    write_file(os.path.join(root, ".env.example"), env_content, force)

    # data/.gitkeep
    write_file(os.path.join(root, "data", ".gitkeep"), "", force)

    print(f"\nProject '{name}' initialized at {root}")
    print("  domain/ entities, value_objects, events")
    print("  application/ use_cases, commands, queries, ports")
    print("  infrastructure/ incoming, outgoing")
    print("  kernel/ container.py")
    print("  tests/ unit, integration")
    print("  data/ (txt file storage)")
    print("  docs/ (tutorials)")
    print("  main.py (interactive console runner)")
    print("  example_usage.py (script examples)")
    print()
    print("Next: python rage.py feature:new <name>")


# ---------------------------------------------------------------------------
# entity:new
# ---------------------------------------------------------------------------

def cmd_entity_new(args: argparse.Namespace) -> None:
    """Generate a new domain entity."""
    root = find_project_root(args.root)
    domain_entities = os.path.join(root, "domain", "entities")
    if not os.path.isdir(domain_entities):
        die("domain/entities/ not found. Run project:init first.")

    name = args.name
    class_name = to_class_name(name)
    module_name = to_snake(name)
    file_path = os.path.join(domain_entities, f"{module_name}.py")
    force = getattr(args, "force", False)
    rich = getattr(args, "rich", False)

    if rich:
        content = f'''"""Domain entity: {class_name}. Rich entity with behavior."""

from dataclasses import dataclass, field
from typing import List
from rage_business_core.bases.entity_base import EntityBase
from rage_business_core.core_types.result import Result


@dataclass
class {class_name}(EntityBase):
    """Rich entity: {class_name}. Has domain methods and validation.

    Not frozen: allows mutation via domain methods.
    Override validate() for business rules.
    """

    # Add domain fields below.
    name: str = ""

    def validate(self) -> Result:
        """Validate entity state."""
        if not self.id:
            return Result.err("{class_name}.id cannot be empty")
        if not self.name:
            return Result.err("{class_name}.name cannot be empty")
        return Result.ok(True)

    # Add domain methods below. Example:
    # def activate(self) -> Result:
    #     if self.status == "active":
    #         return Result.err("Already active")
    #     self.status = "active"
    #     return Result.ok(True)
'''
    else:
        content = f'''"""Domain entity: {class_name}. No external deps."""

from dataclasses import dataclass


@dataclass(frozen=True)
class {class_name}:
    """Entity: {class_name}. Add id and fields."""

    id: str
    # Add domain fields below.
'''
    write_file(file_path, content, force)


# ---------------------------------------------------------------------------
# value_object:new
# ---------------------------------------------------------------------------

def cmd_value_object_new(args: argparse.Namespace) -> None:
    """Generate a new domain value object."""
    root = find_project_root(args.root)
    domain_vo = os.path.join(root, "domain", "value_objects")
    if not os.path.isdir(domain_vo):
        die("domain/value_objects/ not found. Run project:init first.")

    name = args.name
    class_name = to_class_name(name)
    module_name = to_snake(name)
    file_path = os.path.join(domain_vo, f"{module_name}.py")
    force = getattr(args, "force", False)

    content = f'''"""Domain value object: {class_name}. No external deps."""

from dataclasses import dataclass
from rage_business_core.core_types.result import Result


@dataclass(frozen=True)
class {class_name}:
    """Value object: {class_name}. Immutable, compared by value.

    Value objects have no identity (no id field).
    They are equal if all their fields are equal.
    Add validation in create() class method.
    """

    # Add fields below.
    value: str

    @classmethod
    def create(cls, value: str) -> Result:
        """Factory method with validation. Returns Result[{class_name}, str]."""
        if not value or not value.strip():
            return Result.err("{class_name} value cannot be empty")
        return Result.ok(cls(value=value.strip()))
'''
    write_file(file_path, content, force)


# ---------------------------------------------------------------------------
# use_case:new
# ---------------------------------------------------------------------------

def cmd_use_case_new(args: argparse.Namespace) -> None:
    """Generate a new use case."""
    root = find_project_root(args.root)
    app_use_cases = os.path.join(root, "application", "use_cases")
    if not os.path.isdir(app_use_cases):
        die("application/use_cases/ not found. Run project:init first.")

    name = args.name
    class_name = to_class_name(name) + "UseCase"
    module_name = to_snake(name)
    file_path = os.path.join(app_use_cases, f"{module_name}.py")
    force = getattr(args, "force", False)

    content = f'''"""Use case: {class_name}. Deps: domain + ports only."""

from rage_business_core.bases.use_case_base import UseCaseBase
from rage_business_core.core_types.result import Result


class {class_name}(UseCaseBase):
    """Use case: {to_class_name(name)}.

    Inject ports (interfaces) in __init__.
    Implement business logic in _execute().
    """

    def __init__(self):
        """Inject repository, cache, etc. (ports only)."""
        pass

    def _execute(self, command) -> Result:
        """Execute use case. Return Result[T, str]."""
        raise NotImplementedError("Implement {class_name}._execute()")
'''
    write_file(file_path, content, force)


# ---------------------------------------------------------------------------
# command:new
# ---------------------------------------------------------------------------

def cmd_command_new(args: argparse.Namespace) -> None:
    """Generate a new command (input DTO for a use case)."""
    root = find_project_root(args.root)
    app_commands = os.path.join(root, "application", "commands")
    if not os.path.isdir(app_commands):
        die("application/commands/ not found. Run project:init first.")

    name = args.name
    class_name = to_class_name(name) + "Command"
    module_name = to_snake(name) + "_command"
    file_path = os.path.join(app_commands, f"{module_name}.py")
    force = getattr(args, "force", False)

    content = f'''"""Command: {class_name}. Input DTO for use case."""

from dataclasses import dataclass
from rage_business_core.bases.command_base import CommandBase
from rage_business_core.core_types.result import Result


@dataclass(frozen=True)
class {class_name}(CommandBase):
    """Command for {to_class_name(name)} use case.

    Add fields and override validate() for input validation.
    """

    # Add command fields below.

    def validate(self) -> Result:
        """Validate command. Return Result.ok(True) or Result.err(message)."""
        return Result.ok(True)
'''
    write_file(file_path, content, force)


# ---------------------------------------------------------------------------
# query:new
# ---------------------------------------------------------------------------

def cmd_query_new(args: argparse.Namespace) -> None:
    """Generate a new query DTO (CQRS read side)."""
    root = find_project_root(args.root)
    app_queries = os.path.join(root, "application", "queries")
    if not os.path.isdir(app_queries):
        die("application/queries/ not found. Run project:init first.")

    name = args.name
    class_name = to_class_name(name) + "Query"
    module_name = to_snake(name) + "_query"
    file_path = os.path.join(app_queries, f"{module_name}.py")
    force = getattr(args, "force", False)

    content = f'''"""Query: {class_name}. Read-side DTO (CQRS)."""

from dataclasses import dataclass
from rage_business_core.bases.query_base import QueryBase
from rage_business_core.core_types.result import Result


@dataclass(frozen=True)
class {class_name}(QueryBase):
    """Query for {to_class_name(name)}.

    Queries read data. They never mutate state.
    Add filter/pagination fields and validate().
    """

    # Add query fields below.
    page: int = 1
    page_size: int = 20

    def validate(self) -> Result:
        """Validate query. Return Result.ok(True) or Result.err(message)."""
        if self.page < 1:
            return Result.err("page must be >= 1")
        if self.page_size < 1 or self.page_size > 100:
            return Result.err("page_size must be between 1 and 100")
        return Result.ok(True)
'''
    write_file(file_path, content, force)


# ---------------------------------------------------------------------------
# event:new
# ---------------------------------------------------------------------------

def cmd_event_new(args: argparse.Namespace) -> None:
    """Generate a new domain event."""
    root = find_project_root(args.root)
    domain_events = os.path.join(root, "domain", "events")
    if not os.path.isdir(domain_events):
        die("domain/events/ not found. Run project:init first.")

    name = args.name
    class_name = to_class_name(name)
    module_name = to_snake(name)
    file_path = os.path.join(domain_events, f"{module_name}.py")
    force = getattr(args, "force", False)

    content = f'''"""Domain event: {class_name}."""

from dataclasses import dataclass
from rage_business_core.core_types.event_base import EventBase


@dataclass
class {class_name}(EventBase):
    """Domain event: {class_name}."""

    # Add event fields below.
'''
    write_file(file_path, content, force)


# ---------------------------------------------------------------------------
# saga:new
# ---------------------------------------------------------------------------

def cmd_saga_new(args: argparse.Namespace) -> None:
    """Generate a new saga in application/sagas/."""
    root = find_project_root(args.root)
    sagas_dir = os.path.join(root, "application", "sagas")
    if not os.path.isdir(sagas_dir):
        die("application/sagas/ not found. Run project:init first.")

    name = args.name
    class_name = to_class_name(name) + "Saga"
    module_name = to_snake(name) + "_saga"
    file_path = os.path.join(sagas_dir, f"{module_name}.py")
    force = getattr(args, "force", False)

    content = f'''"""Saga: {class_name}. Steps with compensation on failure."""

from rage_business_core.bases.saga_base import SagaBase
from rage_business_core.core_types.result import Result


class {class_name}(SagaBase):
    """Saga for {name}. Add steps in __init__ or via add_step."""

    def __init__(self):
        super().__init__()
        # Example:
        # self.add_step(
        #     "reserve_inventory",
        #     action=lambda: Result.ok(True),
        #     compensation=lambda: Result.ok(True),
        # )
'''
    write_file(file_path, content, force)


# ---------------------------------------------------------------------------
# service:new
# ---------------------------------------------------------------------------

def cmd_service_new(args: argparse.Namespace) -> None:
    """Generate a new domain service in domain/services/."""
    root = find_project_root(args.root)
    services_dir = os.path.join(root, "domain", "services")
    if not os.path.isdir(services_dir):
        die("domain/services/ not found. Run project:init first.")

    name = args.name
    class_name = to_class_name(name) + "Service"
    module_name = to_snake(name) + "_service"
    file_path = os.path.join(services_dir, f"{module_name}.py")
    force = getattr(args, "force", False)

    content = f'''"""Domain service: {class_name}. Stateless logic on entities."""

from rage_business_core.core_types.result import Result


class {class_name}:
    """Domain service for {name}. Receives entities, returns Result."""

    def execute(self, *args, **kwargs) -> Result:
        """Add domain logic. Return Result.ok(...) or Result.err(...)."""
        return Result.ok(None)
'''
    write_file(file_path, content, force)


# ---------------------------------------------------------------------------
# test:new
# ---------------------------------------------------------------------------

def cmd_test_new(args: argparse.Namespace) -> None:
    """Generate a unit test file for an existing use case."""
    root = find_project_root(args.root)
    tests_dir = os.path.join(root, "tests", "unit")
    use_cases_dir = os.path.join(root, "application", "use_cases")
    if not os.path.isdir(tests_dir):
        die("tests/unit/ not found. Run project:init first.")
    if not os.path.isdir(use_cases_dir):
        die("application/use_cases/ not found. Run project:init first.")

    name = args.use_case_name
    module_name = to_snake(name)
    class_name = to_class_name(name) + "UseCase"
    test_file = os.path.join(tests_dir, f"test_{module_name}.py")
    force = getattr(args, "force", False)

    content = f'''"""Unit tests for {class_name}."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from rage_business_core.core_types.result import Result
from application.use_cases.{module_name} import {class_name}


def test_{module_name}_execute():
    """Add mocks for use case dependencies and assert execute() result."""
    # repo = ...  # mock or TxtFileRepository
    # use_case = {class_name}(repo=repo, ...)
    # result = use_case.execute(...)
    # assert result.is_ok() or result.is_err() as expected
    assert True, "TODO: wire mocks and assert"
'''
    write_file(test_file, content, force)


# ---------------------------------------------------------------------------
# port:new
# ---------------------------------------------------------------------------

def cmd_port_new(args: argparse.Namespace) -> None:
    """Generate a new port (interface/protocol)."""
    root = find_project_root(args.root)
    app_ports = os.path.join(root, "application", "ports")
    if not os.path.isdir(app_ports):
        die("application/ports/ not found. Run project:init first.")

    name = args.name
    class_name = to_class_name(name) + "Port"
    module_name = to_snake(name) + "_port"
    file_path = os.path.join(app_ports, f"{module_name}.py")
    force = getattr(args, "force", False)

    content = f'''"""Port: {class_name}. Contract for {to_class_name(name)}."""

from typing import Protocol, Optional, List
from rage_business_core.core_types.result import Result


class {class_name}(Protocol):
    """Contract for {to_class_name(name)}. Implementations in infrastructure/outgoing.

    Define the methods that the application layer needs.
    Implement in infrastructure/outgoing/ with real infrastructure.
    Every method MUST use raise NotImplementedError (not '...').
    """

    # Add port methods below. Example:
    # def get(self, id: str) -> Result[Optional[T], str]:
    #     raise NotImplementedError(f"{{type(self).__name__}} must implement get(id)")
    #
    # def save(self, entity: T) -> Result[T, str]:
    #     raise NotImplementedError(f"{{type(self).__name__}} must implement save(entity)")
'''
    write_file(file_path, content, force)


# ---------------------------------------------------------------------------
# adapter:new
# ---------------------------------------------------------------------------

def cmd_adapter_new(args: argparse.Namespace) -> None:
    """Generate a new outgoing adapter."""
    root = find_project_root(args.root)
    infrastructure_outgoing = os.path.join(root, "infrastructure", "outgoing")
    if not os.path.isdir(infrastructure_outgoing):
        die("infrastructure/outgoing/ not found. Run project:init first.")

    name = args.name
    adapter_type = (args.type or "repository").lower()
    class_name = to_class_name(name)
    module_name = to_snake(name)
    force = getattr(args, "force", False)

    if adapter_type == "repository":
        class_name += "Repository"
        file_path = os.path.join(infrastructure_outgoing, f"{module_name}_repository.py")
        content = f'''"""Outgoing adapter: {class_name}. Implements repository for {to_class_name(name)}."""

from typing import Optional, List
from rage_business_core.core_types.result import Result
from rage_business_core.interfaces.repository_port import Page
from rage_business_core.mocks.txt_file_repository import TxtFileRepository
from domain.entities.{module_name} import {to_class_name(name)}


class {class_name}(TxtFileRepository):
    """Repository for {to_class_name(name)}. Uses TXT file storage.

    Replace with SQLAlchemy, Django ORM, MongoDB, etc.
    Just swap this class in kernel/container.py.
    """

    def __init__(self, file_path: str = "data/{to_plural(module_name)}.txt"):
        super().__init__(file_path, {to_class_name(name)})
'''
    elif adapter_type == "cache":
        class_name += "CacheAdapter"
        file_path = os.path.join(infrastructure_outgoing, f"{module_name}_cache.py")
        content = f'''"""Outgoing adapter: {class_name}. Implements CachePort."""

from rage_business_core.mocks.in_memory_cache import InMemoryCache


class {class_name}(InMemoryCache):
    """Cache adapter for {to_class_name(name)}. Uses in-memory storage.

    Replace with Redis, Memcached, etc.
    Just swap this class in kernel/container.py.
    """

    def __init__(self):
        super().__init__()
'''
    elif adapter_type == "http":
        class_name += "HttpClient"
        file_path = os.path.join(infrastructure_outgoing, f"{module_name}_http_client.py")
        content = f'''"""Outgoing adapter: {class_name}. Implements HttpClientPort."""

from rage_business_core.mocks.mock_http_client import MockHttpClient


class {class_name}(MockHttpClient):
    """HTTP client for {to_class_name(name)} API. Uses mock responses.

    Replace with httpx, requests, aiohttp, etc.
    Just swap this class in kernel/container.py.
    """

    def __init__(self, base_url: str = "https://api.example.com"):
        super().__init__()
        self._base_url = base_url
'''
    elif adapter_type == "queue":
        class_name += "QueueAdapter"
        file_path = os.path.join(infrastructure_outgoing, f"{module_name}_queue.py")
        content = f'''"""Outgoing adapter: {class_name}. Implements QueuePort."""

from rage_business_core.mocks.in_memory_queue import InMemoryQueue


class {class_name}(InMemoryQueue):
    """Queue adapter for {to_class_name(name)}. Uses in-memory queue.

    Replace with boto3 (SQS), pika (RabbitMQ), etc.
    Just swap this class in kernel/container.py.
    """

    def __init__(self):
        super().__init__()
'''
    elif adapter_type == "scheduler":
        class_name += "SchedulerAdapter"
        file_path = os.path.join(infrastructure_outgoing, f"{module_name}_scheduler.py")
        content = f'''"""Outgoing adapter: {class_name}. Implements SchedulerPort."""

from rage_business_core.mocks.mock_scheduler import MockScheduler


class {class_name}(MockScheduler):
    """Scheduler for {to_class_name(name)}. Uses mock scheduler.

    Replace with apscheduler, celery beat, etc.
    Just swap this class in kernel/container.py.
    """

    def __init__(self):
        super().__init__()
'''
    else:
        class_name += "Adapter"
        file_path = os.path.join(infrastructure_outgoing, f"{module_name}_adapter.py")
        content = f'''"""Outgoing adapter: {class_name}."""

from rage_business_core.core_types.result import Result


class {class_name}:
    """Outgoing adapter: {name}. Implement port methods."""

    def __init__(self):
        pass
'''
    write_file(file_path, content, force)


# ---------------------------------------------------------------------------
# incoming:new
# ---------------------------------------------------------------------------

def cmd_incoming_new(args: argparse.Namespace) -> None:
    """Generate a new incoming adapter."""
    root = find_project_root(args.root)
    infrastructure_incoming = os.path.join(root, "infrastructure", "incoming")
    if not os.path.isdir(infrastructure_incoming):
        die("infrastructure/incoming/ not found. Run project:init first.")

    name = args.name
    incoming_type = (args.type or "console").lower()
    class_name = to_class_name(name)
    module_name = to_snake(name)
    force = getattr(args, "force", False)

    if incoming_type == "console":
        file_path = os.path.join(infrastructure_incoming, f"{module_name}_console.py")
        content = f'''"""Incoming adapter: {class_name} Console. Interactive menu for {to_class_name(name)}."""

from rage_business_core.mocks.console_runner import ConsoleRunner
from rage_business_core.mocks.console_presenter import ConsolePresenter


def register_{module_name}_actions(runner: ConsoleRunner, container) -> None:
    """Register {to_class_name(name)} actions in the console runner.

    Call this from main.py:
        from infrastructure.incoming.{module_name}_console import register_{module_name}_actions
        register_{module_name}_actions(runner, container)
    """
    presenter = runner.presenter

    def create_{module_name}():
        """Create a new {to_class_name(name)}."""
        # name = ConsoleRunner.prompt("Name")
        # command = Create{class_name}Command(name=name)
        # use_case = container.get_create_{module_name}_use_case()
        # result = use_case.execute(command)
        # presenter.result(result, "{to_class_name(name)} created")
        presenter.info("Not implemented yet. Add fields and use case logic.")

    def list_{to_plural(module_name)}():
        """List all {to_plural(to_class_name(name))}."""
        # use_case = container.get_list_{to_plural(module_name)}_use_case()
        # result = use_case.execute()
        # if result.is_ok():
        #     items = result.unwrap()
        #     rows = [[str(i.id), i.name] for i in items]
        #     presenter.table(["ID", "Name"], rows)
        presenter.info("Not implemented yet.")

    runner.register_action("Create {to_class_name(name)}", create_{module_name})
    runner.register_action("List {to_plural(to_class_name(name))}", list_{to_plural(module_name)})
'''
    elif incoming_type == "rest":
        file_path = os.path.join(infrastructure_incoming, f"{module_name}_rest.py")
        content = f'''"""Incoming adapter: {class_name} REST API. Stub for FastAPI/Flask."""

# Uncomment and install FastAPI to use:
#
# from fastapi import FastAPI, HTTPException, Depends
# from pydantic import BaseModel
# from kernel.container import get_container
#
#
# class Create{class_name}Request(BaseModel):
#     # Add request fields
#     pass
#
#
# class {class_name}Response(BaseModel):
#     id: str
#     # Add response fields
#
#
# def create_{module_name}_routes(app: FastAPI):
#     """Register {to_class_name(name)} routes."""
#
#     @app.post("/{to_plural(module_name)}", response_model={class_name}Response)
#     def create_{module_name}(request: Create{class_name}Request):
#         container = get_container()
#         # use_case = container.get_create_{module_name}_use_case()
#         # result = use_case.execute(...)
#         # if result.is_err():
#         #     raise HTTPException(status_code=400, detail=result.unwrap_err())
#         # return result.unwrap()
#         raise HTTPException(status_code=501, detail="Not implemented")
#
#     @app.get("/{to_plural(module_name)}")
#     def list_{to_plural(module_name)}():
#         raise HTTPException(status_code=501, detail="Not implemented")
#
#     @app.get("/{to_plural(module_name)}/{{item_id}}")
#     def get_{module_name}(item_id: str):
#         raise HTTPException(status_code=501, detail="Not implemented")

# Placeholder - implement when FastAPI is available
pass
'''
    elif incoming_type == "websocket":
        file_path = os.path.join(infrastructure_incoming, f"{module_name}_websocket.py")
        content = f'''"""Incoming adapter: {class_name} WebSocket. Stub for WebSocket handlers."""

# Uncomment and install websockets/FastAPI to use:
#
# from fastapi import WebSocket, WebSocketDisconnect
# from kernel.container import get_container
#
#
# class {class_name}WebSocketHandler:
#     def __init__(self):
#         self._connections = []
#
#     async def connect(self, websocket: WebSocket):
#         await websocket.accept()
#         self._connections.append(websocket)
#
#     async def disconnect(self, websocket: WebSocket):
#         self._connections.remove(websocket)
#
#     async def handle_message(self, websocket: WebSocket, data: dict):
#         # Process message and respond
#         pass
#
#     async def broadcast(self, message: dict):
#         for connection in self._connections:
#             await connection.send_json(message)

# Placeholder - implement when WebSocket library is available
pass
'''
    elif incoming_type == "cron":
        file_path = os.path.join(infrastructure_incoming, f"{module_name}_cron.py")
        content = f'''"""Incoming adapter: {class_name} Cron. Stub for scheduled tasks."""

# Uncomment and install apscheduler to use:
#
# from apscheduler.schedulers.background import BackgroundScheduler
# from kernel.container import get_container
#
#
# class {class_name}CronScheduler:
#     def __init__(self):
#         self._scheduler = BackgroundScheduler()
#
#     def start(self):
#         # self._scheduler.add_job(
#         #     self._run_task,
#         #     trigger="cron",
#         #     hour=6, minute=0,
#         # )
#         # self._scheduler.start()
#         pass
#
#     def _run_task(self):
#         container = get_container()
#         # use_case = container.get_{module_name}_use_case()
#         # result = use_case.execute()
#         pass
#
#     def stop(self):
#         self._scheduler.shutdown()

# Placeholder - implement when scheduler library is available
pass
'''
    else:
        die(f"Unknown incoming adapter type: {incoming_type}")

    write_file(file_path, content, force)


# ---------------------------------------------------------------------------
# feature:new (the most important command)
# ---------------------------------------------------------------------------

def cmd_feature_new(args: argparse.Namespace) -> None:
    """Generate a complete feature: entity, port, command, query, use case, adapter, console, event, test."""
    root = find_project_root(args.root)
    name = args.name
    class_name = to_class_name(name)
    module_name = to_snake(name)
    plural_name = to_plural(module_name)
    plural_class = to_plural(class_name)
    force = getattr(args, "force", False)

    # Verify project structure
    for d in ["domain/entities", "domain/events", "application/use_cases",
              "application/commands", "application/queries", "application/ports",
              "infrastructure/outgoing", "infrastructure/incoming", "tests/unit", "kernel"]:
        if not os.path.isdir(os.path.join(root, d)):
            die(f"{d}/ not found. Run project:init first.")

    ensure_dir(os.path.join(root, "data"))

    print(f"\nGenerating feature: {class_name}")
    print("-" * 40)

    # 1. Entity
    entity_path = os.path.join(root, "domain", "entities", f"{module_name}.py")
    entity_content = f'''"""Domain entity: {class_name}. No external deps."""

from dataclasses import dataclass


@dataclass(frozen=True)
class {class_name}:
    """Entity: {class_name}."""

    id: str
    name: str
    # Add more domain fields below.
'''
    write_file(entity_path, entity_content, force)

    # 2. Port (repository)
    port_path = os.path.join(root, "application", "ports", f"{module_name}_repository_port.py")
    port_content = f'''"""Port: {class_name}RepositoryPort. Contract for {class_name} persistence."""

from typing import Protocol, Optional, List
from rage_business_core.core_types.result import Result
from rage_business_core.interfaces.repository_port import Page
from domain.entities.{module_name} import {class_name}


class {class_name}RepositoryPort(Protocol):
    """Contract for {class_name} repository. Implementations in infrastructure/outgoing.

    Required methods:
        - get(id) -> Result[Optional[{class_name}], str]
        - save(entity) -> Result[{class_name}, str]
        - delete(id) -> Result[bool, str]
        - get_all() -> Result[List[{class_name}], str]
        - find_by(**criteria) -> Result[List[{class_name}], str]
        - find_paginated(page, page_size, **criteria) -> Result[Page, str]
        - count(**criteria) -> Result[int, str]
    """

    def get(self, id: str) -> Result[Optional[{class_name}], str]:
        raise NotImplementedError(f"{{type(self).__name__}} must implement get(id)")

    def save(self, entity: {class_name}) -> Result[{class_name}, str]:
        raise NotImplementedError(f"{{type(self).__name__}} must implement save(entity)")

    def delete(self, id: str) -> Result[bool, str]:
        raise NotImplementedError(f"{{type(self).__name__}} must implement delete(id)")

    def get_all(self) -> Result[List[{class_name}], str]:
        raise NotImplementedError(f"{{type(self).__name__}} must implement get_all()")

    def find_by(self, **criteria) -> Result[List[{class_name}], str]:
        raise NotImplementedError(f"{{type(self).__name__}} must implement find_by(**criteria)")

    def find_paginated(self, page: int = 1, page_size: int = 20, **criteria) -> Result[Page, str]:
        raise NotImplementedError(f"{{type(self).__name__}} must implement find_paginated(page, page_size)")

    def count(self, **criteria) -> Result[int, str]:
        raise NotImplementedError(f"{{type(self).__name__}} must implement count(**criteria)")
'''
    write_file(port_path, port_content, force)

    # 3. Command (create)
    cmd_path = os.path.join(root, "application", "commands", f"create_{module_name}_command.py")
    cmd_content = f'''"""Command: Create{class_name}Command. Input DTO for creating a {class_name}."""

from dataclasses import dataclass
from rage_business_core.bases.command_base import CommandBase
from rage_business_core.core_types.result import Result


@dataclass(frozen=True)
class Create{class_name}Command(CommandBase):
    """Command to create a new {class_name}."""

    name: str
    # Add more fields as needed.

    def validate(self) -> Result:
        if not self.name or not self.name.strip():
            return Result.err("{class_name} name cannot be empty")
        return Result.ok(True)
'''
    write_file(cmd_path, cmd_content, force)

    # 3b. Command (update)
    update_cmd_path = os.path.join(root, "application", "commands", f"update_{module_name}_command.py")
    update_cmd_content = f'''"""Command: Update{class_name}Command. Input DTO for updating a {class_name}."""

from dataclasses import dataclass
from rage_business_core.bases.command_base import CommandBase
from rage_business_core.core_types.result import Result


@dataclass(frozen=True)
class Update{class_name}Command(CommandBase):
    """Command to update an existing {class_name}."""

    id: str
    name: str
    # Add more fields as needed.

    def validate(self) -> Result:
        if not self.id or not self.id.strip():
            return Result.err("{class_name} id cannot be empty")
        if not self.name or not self.name.strip():
            return Result.err("{class_name} name cannot be empty")
        return Result.ok(True)
'''
    write_file(update_cmd_path, update_cmd_content, force)

    # 3c. Command (delete)
    delete_cmd_path = os.path.join(root, "application", "commands", f"delete_{module_name}_command.py")
    delete_cmd_content = f'''"""Command: Delete{class_name}Command. Input DTO for deleting a {class_name}."""

from dataclasses import dataclass
from rage_business_core.bases.command_base import CommandBase
from rage_business_core.core_types.result import Result


@dataclass(frozen=True)
class Delete{class_name}Command(CommandBase):
    """Command to delete a {class_name} by ID."""

    id: str

    def validate(self) -> Result:
        if not self.id or not self.id.strip():
            return Result.err("{class_name} id cannot be empty")
        return Result.ok(True)
'''
    write_file(delete_cmd_path, delete_cmd_content, force)

    # 4. Query (list + get by id)
    list_query_path = os.path.join(root, "application", "queries", f"list_{plural_name}_query.py")
    list_query_content = f'''"""Query: List{plural_class}Query. Lists {plural_class} with pagination."""

from dataclasses import dataclass
from rage_business_core.bases.query_base import QueryBase
from rage_business_core.core_types.result import Result


@dataclass(frozen=True)
class List{plural_class}Query(QueryBase):
    """Query to list {plural_class} with pagination and optional search."""

    page: int = 1
    page_size: int = 20
    search: str = ""

    def validate(self) -> Result:
        if self.page < 1:
            return Result.err("page must be >= 1")
        if self.page_size < 1 or self.page_size > 100:
            return Result.err("page_size must be between 1 and 100")
        return Result.ok(True)
'''
    write_file(list_query_path, list_query_content, force)

    get_query_path = os.path.join(root, "application", "queries", f"get_{module_name}_query.py")
    get_query_content = f'''"""Query: Get{class_name}Query. Gets a single {class_name} by ID."""

from dataclasses import dataclass
from rage_business_core.bases.query_base import QueryBase
from rage_business_core.core_types.result import Result


@dataclass(frozen=True)
class Get{class_name}Query(QueryBase):
    """Query to get a {class_name} by ID."""

    {module_name}_id: str

    def validate(self) -> Result:
        if not self.{module_name}_id or not self.{module_name}_id.strip():
            return Result.err("{module_name}_id cannot be empty")
        return Result.ok(True)
'''
    write_file(get_query_path, get_query_content, force)

    # 5. Use cases (create + list + get)
    create_uc_path = os.path.join(root, "application", "use_cases", f"create_{module_name}.py")
    create_uc_content = f'''"""Use case: Create{class_name}UseCase. Creates a new {class_name}."""

from rage_business_core.bases.use_case_base import UseCaseBase
from rage_business_core.core_types.result import Result
from rage_business_core.interfaces.id_generator_port import IdGeneratorPort
from rage_business_core.event_bus import EventBus
from application.commands.create_{module_name}_command import Create{class_name}Command
from application.ports.{module_name}_repository_port import {class_name}RepositoryPort
from domain.entities.{module_name} import {class_name}
from domain.events.{module_name}_created import {class_name}Created


class Create{class_name}UseCase(UseCaseBase):
    """Creates a new {class_name}. Validates, saves, and emits event."""

    def __init__(
        self,
        repo: {class_name}RepositoryPort,
        id_generator: IdGeneratorPort,
        event_bus: EventBus,
    ):
        self._repo = repo
        self._id_gen = id_generator
        self._event_bus = event_bus

    def _execute(self, command: Create{class_name}Command) -> Result:
        entity = {class_name}(
            id=self._id_gen.generate(),
            name=command.name.strip(),
        )

        save_result = self._repo.save(entity)
        if save_result.is_err():
            return save_result

        self._event_bus.emit({class_name}Created({module_name}_id=entity.id, name=entity.name))
        return Result.ok(entity)
'''
    write_file(create_uc_path, create_uc_content, force)

    list_uc_path = os.path.join(root, "application", "use_cases", f"list_{plural_name}.py")
    list_uc_content = f'''"""Use case: List{plural_class}UseCase. Lists {plural_class} with pagination."""

from rage_business_core.bases.use_case_base import UseCaseBase
from rage_business_core.core_types.result import Result
from application.queries.list_{plural_name}_query import List{plural_class}Query
from application.ports.{module_name}_repository_port import {class_name}RepositoryPort


class List{plural_class}UseCase(UseCaseBase):
    """Lists {plural_class} with optional pagination."""

    def __init__(self, repo: {class_name}RepositoryPort):
        self._repo = repo

    def _execute(self, query: List{plural_class}Query = None) -> Result:
        if query is None:
            return self._repo.get_all()
        if query.search:
            return self._repo.find_by(name=query.search)
        return self._repo.find_paginated(page=query.page, page_size=query.page_size)
'''
    write_file(list_uc_path, list_uc_content, force)

    get_uc_path = os.path.join(root, "application", "use_cases", f"get_{module_name}.py")
    get_uc_content = f'''"""Use case: Get{class_name}UseCase. Gets a {class_name} by ID."""

from rage_business_core.bases.use_case_base import UseCaseBase
from rage_business_core.core_types.result import Result
from application.queries.get_{module_name}_query import Get{class_name}Query
from application.ports.{module_name}_repository_port import {class_name}RepositoryPort


class Get{class_name}UseCase(UseCaseBase):
    """Gets a single {class_name} by ID."""

    def __init__(self, repo: {class_name}RepositoryPort):
        self._repo = repo

    def _execute(self, query: Get{class_name}Query) -> Result:
        result = self._repo.get(query.{module_name}_id)
        if result.is_ok() and result.unwrap() is None:
            return Result.err(f"{class_name} with id '{{query.{module_name}_id}}' not found")
        return result
'''
    write_file(get_uc_path, get_uc_content, force)

    update_uc_path = os.path.join(root, "application", "use_cases", f"update_{module_name}.py")
    update_uc_content = f'''"""Use case: Update{class_name}UseCase. Updates an existing {class_name}."""

from rage_business_core.bases.use_case_base import UseCaseBase
from rage_business_core.core_types.result import Result
from application.commands.update_{module_name}_command import Update{class_name}Command
from application.ports.{module_name}_repository_port import {class_name}RepositoryPort
from domain.entities.{module_name} import {class_name}
from domain.events.{module_name}_updated import {class_name}Updated


class Update{class_name}UseCase(UseCaseBase):
    """Updates an existing {class_name}. Validates, saves, and emits event."""

    def __init__(self, repo: {class_name}RepositoryPort, event_bus):
        self._repo = repo
        self._event_bus = event_bus

    def _execute(self, command: Update{class_name}Command) -> Result:
        existing = self._repo.get(command.id)
        if existing.is_err():
            return existing
        if existing.unwrap() is None:
            return Result.err(f"{class_name} with id '{{command.id}}' not found")

        entity = {class_name}(
            id=command.id,
            name=command.name.strip(),
        )
        save_result = self._repo.save(entity)
        if save_result.is_err():
            return save_result

        self._event_bus.emit({class_name}Updated({module_name}_id=entity.id, name=entity.name))
        return Result.ok(entity)
'''
    write_file(update_uc_path, update_uc_content, force)

    delete_uc_path = os.path.join(root, "application", "use_cases", f"delete_{module_name}.py")
    delete_uc_content = f'''"""Use case: Delete{class_name}UseCase. Deletes a {class_name} by ID."""

from rage_business_core.bases.use_case_base import UseCaseBase
from rage_business_core.core_types.result import Result
from application.commands.delete_{module_name}_command import Delete{class_name}Command
from application.ports.{module_name}_repository_port import {class_name}RepositoryPort
from domain.events.{module_name}_deleted import {class_name}Deleted


class Delete{class_name}UseCase(UseCaseBase):
    """Deletes a {class_name} by ID. Emits event on success."""

    def __init__(self, repo: {class_name}RepositoryPort, event_bus):
        self._repo = repo
        self._event_bus = event_bus

    def _execute(self, command: Delete{class_name}Command) -> Result:
        existing = self._repo.get(command.id)
        if existing.is_err():
            return existing
        if existing.unwrap() is None:
            return Result.err(f"{class_name} with id '{{command.id}}' not found")

        result = self._repo.delete(command.id)
        if result.is_ok() and result.unwrap():
            self._event_bus.emit({class_name}Deleted({module_name}_id=command.id))
        return result
'''
    write_file(delete_uc_path, delete_uc_content, force)

    # 6. Event
    event_path = os.path.join(root, "domain", "events", f"{module_name}_created.py")
    event_content = f'''"""Domain event: {class_name}Created."""

from dataclasses import dataclass
from rage_business_core.core_types.event_base import EventBase


@dataclass
class {class_name}Created(EventBase):
    """Emitted when a new {class_name} is created."""

    {module_name}_id: str = ""
    name: str = ""
'''
    write_file(event_path, event_content, force)

    event_updated_path = os.path.join(root, "domain", "events", f"{module_name}_updated.py")
    event_updated_content = f'''"""Domain event: {class_name}Updated."""

from dataclasses import dataclass
from rage_business_core.core_types.event_base import EventBase


@dataclass
class {class_name}Updated(EventBase):
    """Emitted when a {class_name} is updated."""

    {module_name}_id: str = ""
    name: str = ""
'''
    write_file(event_updated_path, event_updated_content, force)

    event_deleted_path = os.path.join(root, "domain", "events", f"{module_name}_deleted.py")
    event_deleted_content = f'''"""Domain event: {class_name}Deleted."""

from dataclasses import dataclass
from rage_business_core.core_types.event_base import EventBase


@dataclass
class {class_name}Deleted(EventBase):
    """Emitted when a {class_name} is deleted."""

    {module_name}_id: str = ""
'''
    write_file(event_deleted_path, event_deleted_content, force)

    # 7. Outgoing adapter (TXT file repository)
    adapter_path = os.path.join(root, "infrastructure", "outgoing", f"{module_name}_txt_repository.py")
    adapter_content = f'''"""Outgoing adapter: {class_name}TxtRepository. TXT file storage for {class_name}."""

from rage_business_core.mocks.txt_file_repository import TxtFileRepository
from domain.entities.{module_name} import {class_name}


class {class_name}TxtRepository(TxtFileRepository):
    """TXT file repository for {class_name}.

    Stores data in data/{plural_name}.txt as JSON lines.
    Replace with SQLAlchemy, Django ORM, MongoDB, etc.
    Just swap this class in kernel/container.py.
    """

    def __init__(self, file_path: str = "data/{plural_name}.txt"):
        super().__init__(file_path, {class_name})
'''
    write_file(adapter_path, adapter_content, force)

    # 8. Incoming adapter (console)
    console_path = os.path.join(root, "infrastructure", "incoming", f"{module_name}_console.py")
    console_content = f'''"""Incoming adapter: {class_name} Console. Interactive menu for {class_name}."""

from rage_business_core.mocks.console_runner import ConsoleRunner
from rage_business_core.mocks.console_presenter import ConsolePresenter
from application.commands.create_{module_name}_command import Create{class_name}Command
from application.commands.update_{module_name}_command import Update{class_name}Command
from application.commands.delete_{module_name}_command import Delete{class_name}Command
from application.queries.list_{plural_name}_query import List{plural_class}Query
from application.queries.get_{module_name}_query import Get{class_name}Query


def register_{module_name}_actions(runner: ConsoleRunner, container) -> None:
    """Register {class_name} actions in the console runner.

    Call from main.py:
        from infrastructure.incoming.{module_name}_console import register_{module_name}_actions
        register_{module_name}_actions(runner, container)
    """
    presenter = runner.presenter

    def create_{module_name}():
        name = ConsoleRunner.prompt("Name")
        if not name:
            presenter.warning("Name is required.")
            return
        command = Create{class_name}Command(name=name)
        result = container.get_create_{module_name}_use_case().execute(command)
        if result.is_ok():
            entity = result.unwrap()
            presenter.success("{class_name} created", {{"id": entity.id, "name": entity.name}})
        else:
            presenter.error("Failed to create {class_name}", result.unwrap_err())

    def list_{plural_name}():
        def fetch_page(page, page_size):
            return container.get_{module_name}_repository().find_paginated(page=page, page_size=page_size)
        runner.prompt_paginated_table(
            headers=["ID", "Name"],
            fetch_page_fn=fetch_page,
            row_mapper=lambda i: [str(getattr(i, "id", "")), str(getattr(i, "name", ""))],
            page_size=10,
        )

    def get_{module_name}_by_id():
        {module_name}_id = ConsoleRunner.prompt("{class_name} ID")
        if not {module_name}_id:
            presenter.warning("ID is required.")
            return
        query = Get{class_name}Query({module_name}_id={module_name}_id)
        result = container.get_get_{module_name}_use_case().execute(query)
        if result.is_ok():
            entity = result.unwrap()
            presenter.success("{class_name} found", {{"id": entity.id, "name": entity.name}})
        else:
            presenter.error("{class_name} not found", result.unwrap_err())

    def update_{module_name}():
        {module_name}_id = ConsoleRunner.prompt("{class_name} ID to update")
        if not {module_name}_id:
            presenter.warning("ID is required.")
            return
        query = Get{class_name}Query({module_name}_id={module_name}_id)
        get_result = container.get_get_{module_name}_use_case().execute(query)
        if get_result.is_err() or get_result.unwrap() is None:
            presenter.error("{class_name} not found", get_result.unwrap_err() if get_result.is_err() else "Not found")
            return
        name = ConsoleRunner.prompt("New name", default=get_result.unwrap().name)
        if not name:
            presenter.warning("Name is required.")
            return
        command = Update{class_name}Command(id={module_name}_id, name=name)
        result = container.get_update_{module_name}_use_case().execute(command)
        if result.is_ok():
            presenter.success("{class_name} updated", {{"id": {module_name}_id, "name": name}})
        else:
            presenter.error("Failed to update {class_name}", result.unwrap_err())

    def delete_{module_name}():
        {module_name}_id = ConsoleRunner.prompt("{class_name} ID to delete")
        if not {module_name}_id:
            presenter.warning("ID is required.")
            return
        if ConsoleRunner.prompt_confirm(f"Delete {class_name} '{{{module_name}_id}}'?"):
            command = Delete{class_name}Command(id={module_name}_id)
            result = container.get_delete_{module_name}_use_case().execute(command)
            presenter.result(result, "{class_name} deleted")

    runner.register_action("Create {class_name}", create_{module_name})
    runner.register_action("List {plural_class}", list_{plural_name})
    runner.register_action("Get {class_name} by ID", get_{module_name}_by_id)
    runner.register_action("Update {class_name}", update_{module_name})
    runner.register_action("Delete {class_name}", delete_{module_name})
'''
    write_file(console_path, console_content, force)

    # 9. Unit test
    test_path = os.path.join(root, "tests", "unit", f"test_{module_name}.py")
    test_content = f'''"""Unit tests for {class_name} feature."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from rage_business_core.core_types.result import Result
from rage_business_core.event_bus import EventBus
from rage_business_core.mocks.txt_file_repository import TxtFileRepository
from domain.entities.{module_name} import {class_name}
from application.commands.create_{module_name}_command import Create{class_name}Command
from application.commands.update_{module_name}_command import Update{class_name}Command
from application.commands.delete_{module_name}_command import Delete{class_name}Command
from application.use_cases.create_{module_name} import Create{class_name}UseCase
from application.use_cases.list_{plural_name} import List{plural_class}UseCase
from application.use_cases.get_{module_name} import Get{class_name}UseCase
from application.use_cases.update_{module_name} import Update{class_name}UseCase
from application.use_cases.delete_{module_name} import Delete{class_name}UseCase
from application.queries.get_{module_name}_query import Get{class_name}Query
from application.queries.list_{plural_name}_query import List{plural_class}Query
from domain.events.{module_name}_created import {class_name}Created
from domain.events.{module_name}_updated import {class_name}Updated
from domain.events.{module_name}_deleted import {class_name}Deleted

import tempfile
import os


class MockIdGenerator:
    def __init__(self):
        self._counter = 0

    def generate(self) -> str:
        self._counter += 1
        return f"id_{{self._counter}}"


def _make_repo():
    """Create a temp TxtFileRepository for testing."""
    tmp = tempfile.mktemp(suffix=".txt")
    return TxtFileRepository(tmp, {class_name}), tmp


def test_create_{module_name}():
    repo, tmp = _make_repo()
    event_bus = EventBus()
    id_gen = MockIdGenerator()
    events_received = []
    event_bus.subscribe({class_name}Created, lambda e: events_received.append(e))

    use_case = Create{class_name}UseCase(repo=repo, id_generator=id_gen, event_bus=event_bus)
    command = Create{class_name}Command(name="Test {class_name}")
    result = use_case.execute(command)

    assert result.is_ok(), f"Expected ok, got: {{result}}"
    entity = result.unwrap()
    assert entity.id == "id_1"
    assert entity.name == "Test {class_name}"
    assert len(events_received) == 1
    assert events_received[0].{module_name}_id == "id_1"

    os.unlink(tmp)
    print("  PASS: test_create_{module_name}")


def test_create_{module_name}_validation():
    repo, tmp = _make_repo()
    event_bus = EventBus()
    id_gen = MockIdGenerator()

    use_case = Create{class_name}UseCase(repo=repo, id_generator=id_gen, event_bus=event_bus)
    command = Create{class_name}Command(name="")
    result = use_case.execute(command)

    assert result.is_err(), "Expected validation error"

    os.unlink(tmp)
    print("  PASS: test_create_{module_name}_validation")


def test_list_{plural_name}():
    repo, tmp = _make_repo()
    repo.save({class_name}(id="1", name="First"))
    repo.save({class_name}(id="2", name="Second"))

    use_case = List{plural_class}UseCase(repo=repo)
    result = use_case.execute()

    assert result.is_ok()
    items = result.unwrap()
    assert len(items) == 2

    os.unlink(tmp)
    print("  PASS: test_list_{plural_name}")


def test_get_{module_name}():
    repo, tmp = _make_repo()
    repo.save({class_name}(id="1", name="Test"))

    use_case = Get{class_name}UseCase(repo=repo)
    query = Get{class_name}Query({module_name}_id="1")
    result = use_case.execute(query)

    assert result.is_ok()
    entity = result.unwrap()
    assert entity.name == "Test"

    os.unlink(tmp)
    print("  PASS: test_get_{module_name}")


def test_get_{module_name}_not_found():
    repo, tmp = _make_repo()

    use_case = Get{class_name}UseCase(repo=repo)
    query = Get{class_name}Query({module_name}_id="nonexistent")
    result = use_case.execute(query)

    assert result.is_err()

    os.unlink(tmp)
    print("  PASS: test_get_{module_name}_not_found")


def test_update_{module_name}():
    repo, tmp = _make_repo()
    repo.save({class_name}(id="1", name="Original"))
    event_bus = EventBus()
    events_received = []
    event_bus.subscribe({class_name}Updated, lambda e: events_received.append(e))

    use_case = Update{class_name}UseCase(repo=repo, event_bus=event_bus)
    command = Update{class_name}Command(id="1", name="Updated Name")
    result = use_case.execute(command)

    assert result.is_ok()
    entity = result.unwrap()
    assert entity.name == "Updated Name"
    assert len(events_received) == 1
    assert events_received[0].{module_name}_id == "1"

    os.unlink(tmp)
    print("  PASS: test_update_{module_name}")


def test_update_{module_name}_not_found():
    repo, tmp = _make_repo()
    event_bus = EventBus()

    use_case = Update{class_name}UseCase(repo=repo, event_bus=event_bus)
    command = Update{class_name}Command(id="nonexistent", name="New")
    result = use_case.execute(command)

    assert result.is_err()

    os.unlink(tmp)
    print("  PASS: test_update_{module_name}_not_found")


def test_delete_{module_name}():
    repo, tmp = _make_repo()
    repo.save({class_name}(id="1", name="ToDelete"))
    event_bus = EventBus()
    events_received = []
    event_bus.subscribe({class_name}Deleted, lambda e: events_received.append(e))

    use_case = Delete{class_name}UseCase(repo=repo, event_bus=event_bus)
    command = Delete{class_name}Command(id="1")
    result = use_case.execute(command)

    assert result.is_ok()
    assert result.unwrap() is True
    assert len(events_received) == 1
    assert events_received[0].{module_name}_id == "1"
    get_result = repo.get("1")
    assert get_result.is_ok() and get_result.unwrap() is None

    os.unlink(tmp)
    print("  PASS: test_delete_{module_name}")


def test_delete_{module_name}_not_found():
    repo, tmp = _make_repo()
    event_bus = EventBus()

    use_case = Delete{class_name}UseCase(repo=repo, event_bus=event_bus)
    command = Delete{class_name}Command(id="nonexistent")
    result = use_case.execute(command)

    assert result.is_err()

    os.unlink(tmp)
    print("  PASS: test_delete_{module_name}_not_found")


if __name__ == "__main__":
    print(f"\\nRunning {class_name} tests...")
    print("-" * 40)
    test_create_{module_name}()
    test_create_{module_name}_validation()
    test_list_{plural_name}()
    test_get_{module_name}()
    test_get_{module_name}_not_found()
    test_update_{module_name}()
    test_update_{module_name}_not_found()
    test_delete_{module_name}()
    test_delete_{module_name}_not_found()
    print("\\nAll {class_name} tests passed!")
'''
    write_file(test_path, test_content, force)

    # 10. Update container.py with new wiring
    container_path = os.path.join(root, "kernel", "container.py")
    _update_container_for_feature(container_path, module_name, class_name, plural_name, plural_class)

    # 11. Update main.py with console registration
    main_path = os.path.join(root, "main.py")
    _update_main_for_feature(main_path, module_name, class_name)

    print(f"\nFeature '{class_name}' generated successfully!")
    print(f"  Run tests:   cd {os.path.basename(root)} && python tests/unit/test_{module_name}.py")
    print(f"  Run console: cd {os.path.basename(root)} && python main.py")


def _update_container_for_feature(container_path: str, module_name: str, class_name: str,
                                   plural_name: str, plural_class: str) -> None:
    """Add feature wiring to container.py."""
    if not os.path.exists(container_path):
        return

    with open(container_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Add imports if not present
    import_block = f"""
# --- {class_name} feature ---
from domain.entities.{module_name} import {class_name}
from infrastructure.outgoing.{module_name}_txt_repository import {class_name}TxtRepository
from application.use_cases.create_{module_name} import Create{class_name}UseCase
from application.use_cases.list_{plural_name} import List{plural_class}UseCase
from application.use_cases.get_{module_name} import Get{class_name}UseCase
from application.use_cases.update_{module_name} import Update{class_name}UseCase
from application.use_cases.delete_{module_name} import Delete{class_name}UseCase
"""

    adapter_init = f"""
        # {class_name} feature
        self._{module_name}_repo = {class_name}TxtRepository()
        self._create_{module_name}_uc = Create{class_name}UseCase(
            repo=self._{module_name}_repo,
            id_generator=self._id_generator,
            event_bus=self._event_bus,
        )
        self._list_{plural_name}_uc = List{plural_class}UseCase(repo=self._{module_name}_repo)
        self._get_{module_name}_uc = Get{class_name}UseCase(repo=self._{module_name}_repo)
        self._update_{module_name}_uc = Update{class_name}UseCase(repo=self._{module_name}_repo, event_bus=self._event_bus)
        self._delete_{module_name}_uc = Delete{class_name}UseCase(repo=self._{module_name}_repo, event_bus=self._event_bus)
"""

    getters = f"""
    # {class_name} feature getters
    def get_{module_name}_repository(self):
        return self._{module_name}_repo

    def get_create_{module_name}_use_case(self):
        return self._create_{module_name}_uc

    def get_list_{plural_name}_use_case(self):
        return self._list_{plural_name}_uc

    def get_get_{module_name}_use_case(self):
        return self._get_{module_name}_uc

    def get_update_{module_name}_use_case(self):
        return self._update_{module_name}_uc

    def get_delete_{module_name}_use_case(self):
        return self._delete_{module_name}_uc
"""

    # Check if already added
    if f"{class_name} feature" in content:
        print(f"  skipped: kernel/container.py (already has {class_name} feature)")
        return

    # Insert imports after the existing imports block
    if "class Container:" in content:
        content = content.replace("class Container:", import_block + "\nclass Container:")

    # Insert adapter init after "Register adapters and use cases below."
    if "# Register adapters and use cases below." in content:
        content = content.replace(
            "# Register adapters and use cases below.",
            "# Register adapters and use cases below." + adapter_init
        )

    # Insert getters before "# Global container"
    if "# Global container" in content:
        content = content.replace("# Global container", getters + "\n# Global container")

    with open(container_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"  updated: kernel/container.py ({class_name} feature wired)")


def _update_main_for_feature(main_path: str, module_name: str, class_name: str) -> None:
    """Add feature registration to main.py."""
    if not os.path.exists(main_path):
        return

    with open(main_path, "r", encoding="utf-8") as f:
        content = f.read()

    if f"register_{module_name}_actions" in content:
        print(f"  skipped: main.py (already has {class_name} registration)")
        return

    import_block = f"from infrastructure.incoming.{module_name}_console import register_{module_name}_actions"
    register_line = f"    register_{module_name}_actions(runner, container)"

    # Add import after existing imports
    if "from kernel.container import get_container" in content:
        content = content.replace(
            "from kernel.container import get_container",
            f"from kernel.container import get_container\n{import_block}"
        )

    # Add registration before runner.run()
    if "runner.run()" in content:
        content = content.replace(
            "    runner.run()",
            f"{register_line}\n\n    runner.run()"
        )

    with open(main_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"  updated: main.py ({class_name} console registered)")


# ---------------------------------------------------------------------------
# list:* commands
# ---------------------------------------------------------------------------

def cmd_list_entities(args: argparse.Namespace) -> None:
    """List all domain entities."""
    root = find_project_root(args.root)
    entities_dir = os.path.join(root, "domain", "entities")
    items = list_py_files(entities_dir)
    print(f"\nDomain entities ({len(items)}):")
    for name in items:
        print(f"  - {name} ({to_class_name(name)})")
    if not items:
        print("  (none)")
    print()


def cmd_list_use_cases(args: argparse.Namespace) -> None:
    """List all use cases."""
    root = find_project_root(args.root)
    uc_dir = os.path.join(root, "application", "use_cases")
    items = list_py_files(uc_dir)
    print(f"\nUse cases ({len(items)}):")
    for name in items:
        print(f"  - {name}")
    if not items:
        print("  (none)")
    print()


def cmd_list_ports(args: argparse.Namespace) -> None:
    """List all ports (interfaces)."""
    root = find_project_root(args.root)
    ports_dir = os.path.join(root, "application", "ports")
    items = list_py_files(ports_dir)
    print(f"\nPorts ({len(items)}):")
    for name in items:
        print(f"  - {name}")
    if not items:
        print("  (none)")
    print()


def cmd_list_adapters(args: argparse.Namespace) -> None:
    """List all adapters (incoming + outgoing)."""
    root = find_project_root(args.root)
    outgoing_dir = os.path.join(root, "infrastructure", "outgoing")
    incoming_dir = os.path.join(root, "infrastructure", "incoming")

    outgoing = list_py_files(outgoing_dir)
    incoming = list_py_files(incoming_dir)

    print(f"\nOutgoing adapters ({len(outgoing)}):")
    for name in outgoing:
        print(f"  - {name}")
    if not outgoing:
        print("  (none)")

    print(f"\nIncoming adapters ({len(incoming)}):")
    for name in incoming:
        print(f"  - {name}")
    if not incoming:
        print("  (none)")
    print()


# ---------------------------------------------------------------------------
# doctor helpers
# ---------------------------------------------------------------------------

def _extract_protocol_methods(file_path: str) -> list:
    """Extract public method names from a Protocol class in a .py file.

    Parses lines like '    def method_name(self, ...)' inside a Protocol class.
    Skips dunder methods (__init__, __enter__, etc.).
    """
    methods = []
    if not os.path.isfile(file_path):
        return methods
    try:
        in_class = False
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                stripped = line.strip()
                # Detect class definition with Protocol
                if stripped.startswith("class ") and "Protocol" in stripped:
                    in_class = True
                    continue
                # Detect end of class (next top-level def/class or blank after indent)
                if in_class and stripped and not line.startswith(" ") and not line.startswith("\t"):
                    if stripped.startswith("class ") or stripped.startswith("def "):
                        in_class = False
                        continue
                # Extract method name
                if in_class and stripped.startswith("def "):
                    name = stripped.split("(")[0].replace("def ", "").strip()
                    if not name.startswith("_"):
                        methods.append(name)
    except Exception:
        pass
    return methods


def _extract_class_methods(file_path: str) -> set:
    """Extract all method names from all classes in a .py file.

    Parses lines like '    def method_name(self, ...)'.
    Returns a set for fast lookup.
    """
    methods = set()
    if not os.path.isfile(file_path):
        return methods
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                stripped = line.strip()
                if stripped.startswith("def ") and "self" in stripped:
                    name = stripped.split("(")[0].replace("def ", "").strip()
                    if not name.startswith("_"):
                        methods.add(name)
    except Exception:
        pass
    return methods


# ---------------------------------------------------------------------------
# doctor
# ---------------------------------------------------------------------------

def cmd_doctor(args: argparse.Namespace) -> None:
    """Check project health: missing implementations, tests, etc."""
    root = find_project_root(args.root)
    issues = []
    ok_count = 0

    print("\nRage Doctor - Project Health Check")
    print("=" * 50)

    # Check project structure
    required_dirs = [
        "domain/entities", "domain/events", "domain/value_objects",
        "application/use_cases", "application/commands", "application/queries", "application/ports",
        "infrastructure/incoming", "infrastructure/outgoing",
        "kernel", "tests/unit", "tests/integration",
    ]
    for d in required_dirs:
        path = os.path.join(root, d)
        if os.path.isdir(path):
            ok_count += 1
        else:
            issues.append(f"MISSING directory: {d}/")

    # Check container
    if os.path.isfile(os.path.join(root, "kernel", "container.py")):
        ok_count += 1
    else:
        issues.append("MISSING: kernel/container.py")

    # Check main.py
    if os.path.isfile(os.path.join(root, "main.py")):
        ok_count += 1
    else:
        issues.append("MISSING: main.py (run project:init to create)")

    # Check data directory
    if os.path.isdir(os.path.join(root, "data")):
        ok_count += 1
    else:
        issues.append("MISSING: data/ (for TXT file storage)")

    # Check ports vs adapters (file-level AND method-level)
    ports = list_py_files(os.path.join(root, "application", "ports"))
    outgoing = list_py_files(os.path.join(root, "infrastructure", "outgoing"))

    for port_name in ports:
        base = port_name.replace("_port", "").replace("_repository", "")
        matching_adapters = [a for a in outgoing if base in a]
        if not matching_adapters:
            issues.append(f"PORT without adapter: {port_name} (run adapter:new)")
            continue

        # Method-level check: extract methods from port and verify in adapter
        port_path = os.path.join(root, "application", "ports", f"{port_name}.py")
        port_methods = _extract_protocol_methods(port_path)

        for adapter_name in matching_adapters:
            adapter_path = os.path.join(root, "infrastructure", "outgoing", f"{adapter_name}.py")
            adapter_methods = _extract_class_methods(adapter_path)

            missing = [m for m in port_methods if m not in adapter_methods]
            if missing:
                issues.append(
                    f"ADAPTER '{adapter_name}' missing methods from '{port_name}': {', '.join(missing)}"
                )
            else:
                ok_count += 1

    # Check use cases vs tests
    use_cases = list_py_files(os.path.join(root, "application", "use_cases"))
    tests = list_py_files(os.path.join(root, "tests", "unit"))
    test_names = set(tests)

    for uc_name in use_cases:
        has_test = any(uc_name in t or f"test_{uc_name}" in t for t in test_names)
        if has_test:
            ok_count += 1
        else:
            issues.append(f"USE CASE without test: {uc_name}")

    # Check async use cases: should use async_ports, not sync ports
    for uc_name in use_cases:
        uc_path = os.path.join(root, "application", "use_cases", f"{uc_name}.py")
        if not os.path.isfile(uc_path):
            continue
        try:
            with open(uc_path, "r", encoding="utf-8") as f:
                content = f.read()
            if "AsyncUseCaseBase" in content and "async_ports" not in content:
                issues.append(
                    f"ASYNC USE CASE '{uc_name}' may need async ports (import from rage_business_core.async_ports)"
                )
        except Exception:
            pass

    # Report
    print(f"\n  Checks passed: {ok_count}")
    if issues:
        print(f"  Issues found: {len(issues)}")
        print()
        for issue in issues:
            print(f"  [!] {issue}")
    else:
        print("  No issues found! Project is healthy.")
    print()


# ---------------------------------------------------------------------------
# CLI setup
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Rage Business CLI: scaffold projects using rage_business_core.",
        prog="rage",
    )
    parser.add_argument("--root", "-r", default=".", help="Project root (default: cwd)")
    parser.add_argument("--force", "-f", action="store_true", help="Overwrite existing files")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # project:init
    p_init = subparsers.add_parser("project:init", help="Initialize project layout")
    p_init.add_argument("name", nargs="?", default="my_app", help="Project name")
    p_init.set_defaults(func=cmd_project_init)

    # feature:new
    p_feature = subparsers.add_parser("feature:new", help="Generate complete feature (entity + use cases + adapter + console + test)")
    p_feature.add_argument("name", help="Feature name (e.g. product, order, user)")
    p_feature.set_defaults(func=cmd_feature_new)

    # entity:new
    p_entity = subparsers.add_parser("entity:new", help="Create domain entity")
    p_entity.add_argument("name", help="Entity name (e.g. user, order)")
    p_entity.add_argument("--rich", action="store_true",
                          help="Generate rich entity with EntityBase (domain methods, not frozen)")
    p_entity.set_defaults(func=cmd_entity_new)

    # value_object:new
    p_vo = subparsers.add_parser("value_object:new", help="Create domain value object")
    p_vo.add_argument("name", help="Value object name (e.g. email, money)")
    p_vo.set_defaults(func=cmd_value_object_new)

    # use_case:new
    p_uc = subparsers.add_parser("use_case:new", help="Create use case")
    p_uc.add_argument("name", help="Use case name (e.g. create_user)")
    p_uc.set_defaults(func=cmd_use_case_new)

    # command:new
    p_cmd = subparsers.add_parser("command:new", help="Create command DTO")
    p_cmd.add_argument("name", help="Command name (e.g. create_user)")
    p_cmd.set_defaults(func=cmd_command_new)

    # query:new
    p_query = subparsers.add_parser("query:new", help="Create query DTO")
    p_query.add_argument("name", help="Query name (e.g. list_users)")
    p_query.set_defaults(func=cmd_query_new)

    # event:new
    p_ev = subparsers.add_parser("event:new", help="Create domain event")
    p_ev.add_argument("name", help="Event name (e.g. user_created)")
    p_ev.set_defaults(func=cmd_event_new)

    # saga:new
    p_saga = subparsers.add_parser("saga:new", help="Create saga (steps + compensation)")
    p_saga.add_argument("name", help="Saga name (e.g. place_order)")
    p_saga.set_defaults(func=cmd_saga_new)

    # service:new
    p_svc = subparsers.add_parser("service:new", help="Create domain service")
    p_svc.add_argument("name", help="Service name (e.g. pricing, tax)")
    p_svc.set_defaults(func=cmd_service_new)

    # port:new
    p_port = subparsers.add_parser("port:new", help="Create port (interface)")
    p_port.add_argument("name", help="Port name (e.g. user_repository, payment_gateway)")
    p_port.set_defaults(func=cmd_port_new)

    # adapter:new
    p_adapter = subparsers.add_parser("adapter:new", help="Create outgoing adapter")
    p_adapter.add_argument("name", help="Adapter name")
    p_adapter.add_argument("--type", "-t",
                           choices=["repository", "cache", "http", "queue", "scheduler"],
                           default="repository", help="Adapter type (default: repository)")
    p_adapter.set_defaults(func=cmd_adapter_new)

    # incoming:new
    p_incoming = subparsers.add_parser("incoming:new", help="Create incoming adapter")
    p_incoming.add_argument("name", help="Adapter name")
    p_incoming.add_argument("--type", "-t",
                            choices=["console", "rest", "websocket", "cron"],
                            default="console", help="Adapter type (default: console)")
    p_incoming.set_defaults(func=cmd_incoming_new)

    # test:new
    p_test = subparsers.add_parser("test:new", help="Generate unit test for an existing use case")
    p_test.add_argument("use_case_name", help="Use case name (e.g. create_product, get_order)")
    p_test.set_defaults(func=cmd_test_new)

    # list:*
    p_le = subparsers.add_parser("list:entities", help="List domain entities")
    p_le.set_defaults(func=cmd_list_entities)

    p_lu = subparsers.add_parser("list:use_cases", help="List use cases")
    p_lu.set_defaults(func=cmd_list_use_cases)

    p_lp = subparsers.add_parser("list:ports", help="List ports")
    p_lp.set_defaults(func=cmd_list_ports)

    p_la = subparsers.add_parser("list:adapters", help="List adapters")
    p_la.set_defaults(func=cmd_list_adapters)

    # doctor
    p_doc = subparsers.add_parser("doctor", help="Check project health")
    p_doc.set_defaults(func=cmd_doctor)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
