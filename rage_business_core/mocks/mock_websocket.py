"""Mock WebSocket: records messages sent and simulates connections.

Replace with: websockets, fastapi WebSocket, socket.io, etc.
"""

from typing import Dict, List, Any, Optional, Set
from rage_business_core.core_types.result import Result


class MockWebSocket:
    """Mock WebSocket server for testing.

    Usage:
        ws = MockWebSocket()
        ws.connect("client_1")
        ws.send("client_1", {"type": "update", "data": "..."})
        ws.broadcast({"type": "notification", "text": "Hello"})

        # Check what was sent (for testing)
        messages = ws.get_messages("client_1")
    """

    def __init__(self) -> None:
        self._clients: Set[str] = set()
        self._channels: Dict[str, Set[str]] = {}
        self._messages: Dict[str, List[Any]] = {}
        self._broadcasts: List[Any] = []

    def connect(self, client_id: str, channel: Optional[str] = None) -> None:
        """Simulate client connection."""
        self._clients.add(client_id)
        self._messages.setdefault(client_id, [])
        if channel:
            self._channels.setdefault(channel, set()).add(client_id)

    def disconnect(self, client_id: str) -> None:
        """Simulate client disconnection."""
        self._clients.discard(client_id)
        for ch_clients in self._channels.values():
            ch_clients.discard(client_id)

    def send(self, client_id: str, message: Any) -> Result:
        """Send message to client. Returns Result[bool, str]."""
        if client_id not in self._clients:
            return Result.err(f"Client '{client_id}' not connected")
        self._messages.setdefault(client_id, []).append(message)
        return Result.ok(True)

    def broadcast(self, message: Any, channel: Optional[str] = None) -> Result:
        """Broadcast to all clients (or channel). Returns Result[int, str]."""
        try:
            if channel:
                targets = self._channels.get(channel, set())
            else:
                targets = self._clients

            count = 0
            for client_id in targets:
                self._messages.setdefault(client_id, []).append(message)
                count += 1

            self._broadcasts.append(message)
            return Result.ok(count)
        except Exception as e:
            return Result.err(str(e))

    def close(self, client_id: str, reason: Optional[str] = None) -> Result:
        """Close client connection. Returns Result[bool, str]."""
        if client_id not in self._clients:
            return Result.err(f"Client '{client_id}' not connected")
        self.disconnect(client_id)
        return Result.ok(True)

    def is_connected(self, client_id: str) -> bool:
        return client_id in self._clients

    def get_connected_clients(self, channel: Optional[str] = None) -> list:
        if channel:
            return list(self._channels.get(channel, set()))
        return list(self._clients)

    # Testing helpers
    def get_messages(self, client_id: str) -> List[Any]:
        """Get all messages sent to a client."""
        return self._messages.get(client_id, []).copy()

    def get_broadcasts(self) -> List[Any]:
        """Get all broadcast messages."""
        return self._broadcasts.copy()

    def clear(self) -> None:
        """Clear all state."""
        self._clients.clear()
        self._channels.clear()
        self._messages.clear()
        self._broadcasts.clear()
