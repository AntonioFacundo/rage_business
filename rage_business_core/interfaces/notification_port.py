"""Generic notification port. No implementation."""

from typing import Protocol, Optional, Dict, Any, List
from dataclasses import dataclass, field
from rage_business_core.core_types.result import Result


@dataclass(frozen=True)
class Notification:
    """Represents a notification to send."""

    recipient: str
    subject: str
    body: str
    channel: str = "default"  # email, sms, push, slack, etc.
    metadata: Dict[str, Any] = field(default_factory=dict)


class NotificationPort(Protocol):
    """Contract for sending notifications. Implementations in platform/outgoing.

    Required methods:
        - send(notification) -> Result[bool, str]
        - send_batch(notifications) -> Result[int, str]
    """

    def send(self, notification: Notification) -> Result[bool, str]:
        """Send a single notification."""
        raise NotImplementedError(f"{type(self).__name__} must implement send(notification)")

    def send_batch(self, notifications: List[Notification]) -> Result[int, str]:
        """Send batch of notifications. Returns Result[count_sent, error]."""
        raise NotImplementedError(f"{type(self).__name__} must implement send_batch(notifications)")
