"""Queue/message broker port. No implementation."""

from typing import Protocol, Optional, Any, Dict
from dataclasses import dataclass, field
from rage_business_core.core_types.result import Result


@dataclass(frozen=True)
class QueueMessage:
    """Represents a message from a queue."""

    message_id: str
    body: Any
    attributes: Dict[str, str] = field(default_factory=dict)
    receipt_handle: Optional[str] = None


class QueuePort(Protocol):
    """Contract for message queue. Implementations in platform/outgoing.

    Required methods:
        - send(queue_name, body, attributes?) -> Result[str, str]
        - receive(queue_name, max_messages?, wait_seconds?) -> Result[list, str]
        - ack(queue_name, receipt_handle) -> Result[bool, str]
        - nack(queue_name, receipt_handle) -> Result[bool, str]
        - purge(queue_name) -> Result[bool, str]
    """

    def send(self, queue_name: str, body: Any, attributes: Optional[Dict[str, str]] = None) -> Result[str, str]:
        """Send message to queue. Returns Result[message_id, error]."""
        raise NotImplementedError(f"{type(self).__name__} must implement send(queue_name, body)")

    def receive(self, queue_name: str, max_messages: int = 1, wait_seconds: int = 0) -> Result[list, str]:
        """Receive messages from queue. Returns Result[List[QueueMessage], error]."""
        raise NotImplementedError(f"{type(self).__name__} must implement receive(queue_name)")

    def ack(self, queue_name: str, receipt_handle: str) -> Result[bool, str]:
        """Acknowledge (delete) a processed message."""
        raise NotImplementedError(f"{type(self).__name__} must implement ack(queue_name, receipt_handle)")

    def nack(self, queue_name: str, receipt_handle: str) -> Result[bool, str]:
        """Negative acknowledge (return message to queue)."""
        raise NotImplementedError(f"{type(self).__name__} must implement nack(queue_name, receipt_handle)")

    def purge(self, queue_name: str) -> Result[bool, str]:
        """Purge all messages from queue."""
        raise NotImplementedError(f"{type(self).__name__} must implement purge(queue_name)")
