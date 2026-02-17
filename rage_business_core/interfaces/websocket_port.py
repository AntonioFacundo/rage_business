"""WebSocket port. No implementation."""

from typing import Protocol, Optional, Any, Callable
from rage_business_core.core_types.result import Result


class WebSocketPort(Protocol):
    """Contract for WebSocket communication. Implementations in platform/outgoing.

    Required methods:
        - send(client_id, message) -> Result[bool, str]
        - broadcast(message, channel?) -> Result[int, str]
        - close(client_id, reason?) -> Result[bool, str]
        - is_connected(client_id) -> bool
        - get_connected_clients(channel?) -> list
    """

    def send(self, client_id: str, message: Any) -> Result[bool, str]:
        """Send message to specific client."""
        raise NotImplementedError(f"{type(self).__name__} must implement send(client_id, message)")

    def broadcast(self, message: Any, channel: Optional[str] = None) -> Result[int, str]:
        """Broadcast message to all clients (or channel). Returns Result[count_sent, error]."""
        raise NotImplementedError(f"{type(self).__name__} must implement broadcast(message)")

    def close(self, client_id: str, reason: Optional[str] = None) -> Result[bool, str]:
        """Close connection with a client."""
        raise NotImplementedError(f"{type(self).__name__} must implement close(client_id)")

    def is_connected(self, client_id: str) -> bool:
        """Check if a client is connected."""
        raise NotImplementedError(f"{type(self).__name__} must implement is_connected(client_id)")

    def get_connected_clients(self, channel: Optional[str] = None) -> list:
        """Get list of connected client IDs."""
        raise NotImplementedError(f"{type(self).__name__} must implement get_connected_clients()")
