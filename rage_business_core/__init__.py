"""Rage Business Core: Framework for business logic with clean architecture.

This core contains only generic infrastructure:
- Types: Result, Option, EventBase, ids, timestamp
- Ports (interfaces): LoggerPort, ClockPort, RngPort, RepositoryPort, etc.
- Base classes: UseCaseBase, CommandBase, QueryBase, Middleware
- EventBus for domain events
- Deterministic RNG for reproducibility
- Default mocks: TxtFileRepository, ConsoleRunner, InMemoryQueue, etc.

ZERO external dependencies (stdlib only).
ZERO application code (infrastructure only).
"""

from rage_business_core.version import CORE_VERSION
from rage_business_core.core_types.result import Result
from rage_business_core.core_types.option import Option
from rage_business_core.core_types.event_base import EventBase
from rage_business_core.core_types.ids import is_valid_id, require_valid_id
from rage_business_core.event_bus import EventBus
from rage_business_core.rng import DeterministicRng

# Ports (interfaces) - import as needed
from rage_business_core.interfaces.logger_port import LoggerPort
from rage_business_core.interfaces.clock_port import ClockPort
from rage_business_core.interfaces.rng_port import RngPort
from rage_business_core.interfaces.profiling_port import ProfilingPort
from rage_business_core.interfaces.file_store_port import FileStorePort
from rage_business_core.interfaces.cache_port import CachePort
from rage_business_core.interfaces.repository_port import RepositoryPort, Page
from rage_business_core.interfaces.unit_of_work_port import UnitOfWorkPort
from rage_business_core.interfaces.event_publisher_port import EventPublisherPort
from rage_business_core.interfaces.id_generator_port import IdGeneratorPort
from rage_business_core.interfaces.http_client_port import HttpClientPort, HttpResponse
from rage_business_core.interfaces.queue_port import QueuePort, QueueMessage
from rage_business_core.interfaces.websocket_port import WebSocketPort
from rage_business_core.interfaces.scheduler_port import SchedulerPort, ScheduledJob
from rage_business_core.interfaces.notification_port import NotificationPort, Notification

from rage_business_core.interfaces.auth_port import AuthPort

# Base classes
from rage_business_core.bases.use_case_base import UseCaseBase
from rage_business_core.bases.async_use_case_base import AsyncUseCaseBase
from rage_business_core.bases.command_base import CommandBase
from rage_business_core.bases.query_base import QueryBase
from rage_business_core.bases.middleware import Middleware, MiddlewarePipeline
from rage_business_core.bases.entity_base import EntityBase
from rage_business_core.bases.user_context import UserContext
from rage_business_core.bases.auth_middleware import AuthMiddleware

__version__ = CORE_VERSION
__all__ = [
    "CORE_VERSION",
    "Result",
    "Option",
    "EventBase",
    "is_valid_id",
    "require_valid_id",
    "EventBus",
    "DeterministicRng",
    "Page",
    # Ports
    "LoggerPort",
    "ClockPort",
    "RngPort",
    "ProfilingPort",
    "FileStorePort",
    "CachePort",
    "RepositoryPort",
    "UnitOfWorkPort",
    "EventPublisherPort",
    "IdGeneratorPort",
    "HttpClientPort",
    "HttpResponse",
    "QueuePort",
    "QueueMessage",
    "WebSocketPort",
    "SchedulerPort",
    "ScheduledJob",
    "NotificationPort",
    "Notification",
    "AuthPort",
    # Base classes
    "UseCaseBase",
    "AsyncUseCaseBase",
    "CommandBase",
    "QueryBase",
    "Middleware",
    "MiddlewarePipeline",
    "EntityBase",
    "UserContext",
    "AuthMiddleware",
]
