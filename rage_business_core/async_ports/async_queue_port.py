"""Async queue/message broker port. No implementation."""

from typing import Protocol, Optional, Any, Dict
from rage_business_core.core_types.result import Result


class AsyncQueuePort(Protocol):
    """Async contract for message queue. Implementations in platform/outgoing.

    Required methods (all async):
        - send(queue_name, body, attributes?) -> Result[str, str]
        - receive(queue_name, max_messages?, wait_seconds?) -> Result[list, str]
        - ack(queue_name, receipt_handle) -> Result[bool, str]
        - nack(queue_name, receipt_handle) -> Result[bool, str]
        - purge(queue_name) -> Result[bool, str]

    Replace with: aioboto3 (SQS), aio-pika (RabbitMQ), etc.
    """

    async def send(self, queue_name: str, body: Any, attributes: Optional[Dict[str, str]] = None) -> Result[str, str]:
        raise NotImplementedError(f"{type(self).__name__} must implement async send(queue_name, body)")

    async def receive(self, queue_name: str, max_messages: int = 1, wait_seconds: int = 0) -> Result[list, str]:
        raise NotImplementedError(f"{type(self).__name__} must implement async receive(queue_name)")

    async def ack(self, queue_name: str, receipt_handle: str) -> Result[bool, str]:
        raise NotImplementedError(f"{type(self).__name__} must implement async ack(queue_name, receipt_handle)")

    async def nack(self, queue_name: str, receipt_handle: str) -> Result[bool, str]:
        raise NotImplementedError(f"{type(self).__name__} must implement async nack(queue_name, receipt_handle)")

    async def purge(self, queue_name: str) -> Result[bool, str]:
        raise NotImplementedError(f"{type(self).__name__} must implement async purge(queue_name)")
