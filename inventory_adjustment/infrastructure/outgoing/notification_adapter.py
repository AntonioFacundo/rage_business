"""Outgoing adapter: NotificationAdapter. Implements NotificationPort."""

from typing import List
from rage_business_core.core_types.result import Result
from application.ports.notification_port import NotificationPort


class ConsoleNotificationAdapter(NotificationPort):
    """Console implementation for testing. Replace with WebSocket/SSE/etc. in production."""

    def __init__(self):
        self._notifications: List[dict] = []

    def notify_delta_saved(self, item_id: str, delta: int) -> Result[bool, str]:
        """Notify UI that delta was saved during blackout."""
        print(f"[NOTIFY] Delta saved: item={item_id}, delta={delta}")
        self._notifications.append({"type": "delta_saved", "item_id": item_id, "delta": delta})
        return Result.ok(True)

    def notify_adjustment_applied(self, item_id: str, new_quantity: int) -> Result[bool, str]:
        """Notify UI that adjustment was applied."""
        print(f"[NOTIFY] Adjustment applied: item={item_id}, quantity={new_quantity}")
        self._notifications.append({"type": "adjustment_applied", "item_id": item_id, "new_quantity": new_quantity})
        return Result.ok(True)

    def notify_error(self, item_id: str, error_message: str) -> Result[bool, str]:
        """Notify UI of error."""
        print(f"[NOTIFY] Error: item={item_id}, error={error_message}")
        self._notifications.append({"type": "error", "item_id": item_id, "error": error_message})
        return Result.ok(True)

    def get_notifications(self) -> List[dict]:
        """Get all notifications (for testing)."""
        return self._notifications.copy()


# Example WebSocket implementation (commented):
# class WebSocketNotificationAdapter(NotificationPort):
#     """WebSocket implementation. Wire WebSocket manager here."""
#
#     def __init__(self, websocket_manager):
#         self._manager = websocket_manager
#
#     def notify_delta_saved(self, item_id: str, delta: int) -> Result[bool, str]:
#         try:
#             self._manager.broadcast({
#                 "type": "delta_saved",
#                 "item_id": item_id,
#                 "delta": delta
#             })
#             return Result.ok(True)
#         except Exception as e:
#             return Result.err(str(e))
#
#     def notify_adjustment_applied(self, item_id: str, new_quantity: int) -> Result[bool, str]:
#         try:
#             self._manager.broadcast({
#                 "type": "adjustment_applied",
#                 "item_id": item_id,
#                 "new_quantity": new_quantity
#             })
#             return Result.ok(True)
#         except Exception as e:
#             return Result.err(str(e))
#
#     def notify_error(self, item_id: str, error_message: str) -> Result[bool, str]:
#         try:
#             self._manager.broadcast({
#                 "type": "error",
#                 "item_id": item_id,
#                 "error": error_message
#             })
#             return Result.ok(True)
#         except Exception as e:
#             return Result.err(str(e))
