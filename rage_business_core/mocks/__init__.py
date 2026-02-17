"""Default mock implementations for running projects without external dependencies.

These mocks allow a project to be fully functional using only:
- TXT files as database (JSON lines)
- Console as presentation layer
- In-memory queues, caches, etc.

Replace with real implementations when ready for production.
"""

from rage_business_core.mocks.txt_file_repository import TxtFileRepository
from rage_business_core.mocks.console_presenter import ConsolePresenter
from rage_business_core.mocks.console_runner import ConsoleRunner
from rage_business_core.mocks.in_memory_queue import InMemoryQueue
from rage_business_core.mocks.in_memory_cache import InMemoryCache
from rage_business_core.mocks.in_memory_unit_of_work import InMemoryUnitOfWork
from rage_business_core.mocks.mock_http_client import MockHttpClient
from rage_business_core.mocks.mock_scheduler import MockScheduler
from rage_business_core.mocks.mock_websocket import MockWebSocket
from rage_business_core.mocks.mock_notification import MockNotification
from rage_business_core.mocks.mock_auth import MockAuth
from rage_business_core.mocks.local_file_store import LocalFileStore
from rage_business_core.mocks.file_logger import FileLogger
from rage_business_core.mocks.console_logger import ConsoleLogger
from rage_business_core.mocks.dict_config import DictConfig
from rage_business_core.mocks.mock_health import MockHealth

__all__ = [
    "TxtFileRepository",
    "ConsolePresenter",
    "ConsoleRunner",
    "InMemoryQueue",
    "InMemoryCache",
    "InMemoryUnitOfWork",
    "MockHttpClient",
    "MockScheduler",
    "MockWebSocket",
    "MockNotification",
    "MockAuth",
    "LocalFileStore",
    "FileLogger",
    "ConsoleLogger",
    "DictConfig",
    "MockHealth",
]
