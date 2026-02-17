"""Mock notification: prints to console and records notifications.

Replace with: sendgrid, twilio, firebase, slack-sdk, etc.
"""

from typing import List
from rage_business_core.core_types.result import Result
from rage_business_core.interfaces.notification_port import Notification


class MockNotification:
    """Mock notification service that prints to console and records.

    Usage:
        notifier = MockNotification()
        notifier.send(Notification(
            recipient="user@example.com",
            subject="Order Confirmed",
            body="Your order #123 has been confirmed.",
            channel="email",
        ))

        # Check sent notifications (for testing)
        sent = notifier.get_sent()
    """

    def __init__(self, verbose: bool = True) -> None:
        self._sent: List[Notification] = []
        self._verbose = verbose

    def send(self, notification: Notification) -> Result:
        """Send notification (prints to console). Returns Result[bool, str]."""
        try:
            self._sent.append(notification)
            if self._verbose:
                print(f"  [NOTIFICATION] [{notification.channel}] To: {notification.recipient}")
                print(f"    Subject: {notification.subject}")
                print(f"    Body: {notification.body}")
            return Result.ok(True)
        except Exception as e:
            return Result.err(str(e))

    def send_batch(self, notifications: List[Notification]) -> Result:
        """Send batch of notifications. Returns Result[int, str]."""
        try:
            count = 0
            for n in notifications:
                result = self.send(n)
                if result.is_ok():
                    count += 1
            return Result.ok(count)
        except Exception as e:
            return Result.err(str(e))

    # Testing helpers
    def get_sent(self) -> List[Notification]:
        """Get all sent notifications."""
        return self._sent.copy()

    def clear(self) -> None:
        """Clear sent notifications."""
        self._sent.clear()

    def count(self) -> int:
        """Get count of sent notifications."""
        return len(self._sent)
