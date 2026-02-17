"""Port: NotificationPort. Contract for UI notifications."""

from typing import Protocol
from rage_business_core.core_types.result import Result


class NotificationPort(Protocol):
    """Contract for UI notifications. Implementations in infrastructure/outgoing.

    Required methods:
        - notify_delta_saved(item_id, delta) -> Result[bool, str]
        - notify_adjustment_applied(item_id, new_quantity) -> Result[bool, str]
        - notify_error(item_id, error_message) -> Result[bool, str]
    """

    def notify_delta_saved(self, item_id: str, delta: int) -> Result[bool, str]:
        """Notify UI that delta was saved during blackout. Returns Result[bool, str]."""
        raise NotImplementedError(f"{type(self).__name__} must implement notify_delta_saved(item_id, delta)")

    def notify_adjustment_applied(self, item_id: str, new_quantity: int) -> Result[bool, str]:
        """Notify UI that adjustment was applied. Returns Result[bool, str]."""
        raise NotImplementedError(f"{type(self).__name__} must implement notify_adjustment_applied(item_id, new_quantity)")

    def notify_error(self, item_id: str, error_message: str) -> Result[bool, str]:
        """Notify UI of error. Returns Result[bool, str]."""
        raise NotImplementedError(f"{type(self).__name__} must implement notify_error(item_id, error_message)")
