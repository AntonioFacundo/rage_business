"""In-memory queue: mock for message queues (SQS, RabbitMQ, etc.).

Replace with: boto3 (SQS), pika (RabbitMQ), redis, confluent-kafka, etc.
"""

import uuid
from typing import Dict, List, Any, Optional
from collections import deque
from rage_business_core.core_types.result import Result
from rage_business_core.interfaces.queue_port import QueueMessage


class InMemoryQueue:
    """In-memory message queue for testing.

    Usage:
        queue = InMemoryQueue()
        queue.send("orders", {"order_id": "123", "total": 99.99})
        messages = queue.receive("orders").unwrap()
        queue.ack("orders", messages[0].receipt_handle)
    """

    def __init__(self) -> None:
        self._queues: Dict[str, deque] = {}
        self._in_flight: Dict[str, Dict[str, QueueMessage]] = {}

    def _ensure_queue(self, queue_name: str) -> None:
        if queue_name not in self._queues:
            self._queues[queue_name] = deque()
            self._in_flight[queue_name] = {}

    def send(self, queue_name: str, body: Any, attributes: Optional[Dict[str, str]] = None) -> Result:
        """Send message to queue. Returns Result[message_id, error]."""
        try:
            self._ensure_queue(queue_name)
            msg_id = str(uuid.uuid4())
            msg = QueueMessage(
                message_id=msg_id,
                body=body,
                attributes=attributes or {},
                receipt_handle=msg_id,
            )
            self._queues[queue_name].append(msg)
            return Result.ok(msg_id)
        except Exception as e:
            return Result.err(str(e))

    def receive(self, queue_name: str, max_messages: int = 1, wait_seconds: int = 0) -> Result:
        """Receive messages. Returns Result[List[QueueMessage], error]."""
        try:
            self._ensure_queue(queue_name)
            messages = []
            for _ in range(min(max_messages, len(self._queues[queue_name]))):
                msg = self._queues[queue_name].popleft()
                self._in_flight[queue_name][msg.receipt_handle] = msg
                messages.append(msg)
            return Result.ok(messages)
        except Exception as e:
            return Result.err(str(e))

    def ack(self, queue_name: str, receipt_handle: str) -> Result:
        """Acknowledge message (remove from in-flight). Returns Result[bool, error]."""
        try:
            self._ensure_queue(queue_name)
            if receipt_handle in self._in_flight.get(queue_name, {}):
                del self._in_flight[queue_name][receipt_handle]
                return Result.ok(True)
            return Result.err(f"Message {receipt_handle} not found in flight")
        except Exception as e:
            return Result.err(str(e))

    def nack(self, queue_name: str, receipt_handle: str) -> Result:
        """Return message to queue. Returns Result[bool, error]."""
        try:
            self._ensure_queue(queue_name)
            if receipt_handle in self._in_flight.get(queue_name, {}):
                msg = self._in_flight[queue_name].pop(receipt_handle)
                self._queues[queue_name].appendleft(msg)
                return Result.ok(True)
            return Result.err(f"Message {receipt_handle} not found in flight")
        except Exception as e:
            return Result.err(str(e))

    def purge(self, queue_name: str) -> Result:
        """Purge all messages. Returns Result[bool, error]."""
        try:
            self._ensure_queue(queue_name)
            self._queues[queue_name].clear()
            self._in_flight[queue_name].clear()
            return Result.ok(True)
        except Exception as e:
            return Result.err(str(e))

    def pending_count(self, queue_name: str) -> int:
        """Get count of pending messages (for testing)."""
        return len(self._queues.get(queue_name, []))

    def in_flight_count(self, queue_name: str) -> int:
        """Get count of in-flight messages (for testing)."""
        return len(self._in_flight.get(queue_name, {}))
