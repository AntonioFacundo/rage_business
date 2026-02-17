"""Composition root: wire ports to adapters, create use cases."""

import importlib
import importlib.util
import os
import sys
from pathlib import Path

# Ensure project root is in path
_project_root = str(Path(__file__).parent.parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)


def _load(module_name: str, file_path: str):
    """Load a module from explicit file path.

    Python has a stdlib module called 'platform', so 'from platform.outgoing...'
    would fail. This helper loads modules by file path to avoid the collision.
    """
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# Core infrastructure
from rage_business_core.event_bus import EventBus
from rage_business_core.interfaces.clock_port import ClockPort
from rage_business_core.interfaces.id_generator_port import IdGeneratorPort



# --- Order feature ---
from domain.entities.order import Order
_order_repo_mod = _load("order_txt_repository",
    os.path.join(_project_root, "platform", "outgoing", "order_txt_repository.py"))
OrderTxtRepository = _order_repo_mod.OrderTxtRepository
from application.use_cases.create_order import CreateOrderUseCase
from application.use_cases.list_orders import ListOrdersUseCase
from application.use_cases.get_order import GetOrderUseCase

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
        # Order feature
        self._order_repo = OrderTxtRepository()
        self._create_order_uc = CreateOrderUseCase(
            repo=self._order_repo,
            id_generator=self._id_generator,
            event_bus=self._event_bus,
        )
        self._list_orders_uc = ListOrdersUseCase(repo=self._order_repo)
        self._get_order_uc = GetOrderUseCase(repo=self._order_repo)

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



    # Order feature getters
    def get_order_repository(self):
        return self._order_repo

    def get_create_order_use_case(self):
        return self._create_order_uc

    def get_list_orders_use_case(self):
        return self._list_orders_uc

    def get_get_order_use_case(self):
        return self._get_order_uc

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
