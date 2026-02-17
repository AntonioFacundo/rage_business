# Tutorial 05: Adding Message Queues (SQS / RabbitMQ)

## When to Use Queues

- Async processing (send email after order placed)
- Decoupling services (order service -> inventory service)
- Rate limiting (process N messages per second)
- Retry logic (failed messages go back to queue)

## Option A: AWS SQS

### Step 1: Install

```bash
pip install boto3
```

### Step 2: Create SQS Adapter

```python
# infrastructure/outgoing/sqs_queue_adapter.py

import json
import boto3
from typing import Dict, Any, Optional, List
from rage_business_core.core_types.result import Result
from rage_business_core.interfaces.queue_port import QueueMessage


class SQSQueueAdapter:
    """AWS SQS queue adapter."""

    def __init__(self, region: str = "us-east-1", endpoint_url: str = None):
        self._client = boto3.client(
            "sqs",
            region_name=region,
            endpoint_url=endpoint_url,  # For localstack testing
        )
        self._queue_urls: Dict[str, str] = {}

    def _get_queue_url(self, queue_name: str) -> str:
        if queue_name not in self._queue_urls:
            response = self._client.get_queue_url(QueueName=queue_name)
            self._queue_urls[queue_name] = response["QueueUrl"]
        return self._queue_urls[queue_name]

    def send(self, queue_name: str, body: Any, attributes: Optional[Dict[str, str]] = None) -> Result:
        try:
            url = self._get_queue_url(queue_name)
            msg_attrs = {}
            for k, v in (attributes or {}).items():
                msg_attrs[k] = {"DataType": "String", "StringValue": v}

            response = self._client.send_message(
                QueueUrl=url,
                MessageBody=json.dumps(body),
                MessageAttributes=msg_attrs,
            )
            return Result.ok(response["MessageId"])
        except Exception as e:
            return Result.err(str(e))

    def receive(self, queue_name: str, max_messages: int = 1, wait_seconds: int = 0) -> Result:
        try:
            url = self._get_queue_url(queue_name)
            response = self._client.receive_message(
                QueueUrl=url,
                MaxNumberOfMessages=min(max_messages, 10),
                WaitTimeSeconds=wait_seconds,
            )
            messages = []
            for msg in response.get("Messages", []):
                messages.append(QueueMessage(
                    message_id=msg["MessageId"],
                    body=json.loads(msg["Body"]),
                    receipt_handle=msg["ReceiptHandle"],
                ))
            return Result.ok(messages)
        except Exception as e:
            return Result.err(str(e))

    def ack(self, queue_name: str, receipt_handle: str) -> Result:
        try:
            url = self._get_queue_url(queue_name)
            self._client.delete_message(QueueUrl=url, ReceiptHandle=receipt_handle)
            return Result.ok(True)
        except Exception as e:
            return Result.err(str(e))

    def nack(self, queue_name: str, receipt_handle: str) -> Result:
        try:
            url = self._get_queue_url(queue_name)
            self._client.change_message_visibility(
                QueueUrl=url, ReceiptHandle=receipt_handle, VisibilityTimeout=0
            )
            return Result.ok(True)
        except Exception as e:
            return Result.err(str(e))

    def purge(self, queue_name: str) -> Result:
        try:
            url = self._get_queue_url(queue_name)
            self._client.purge_queue(QueueUrl=url)
            return Result.ok(True)
        except Exception as e:
            return Result.err(str(e))
```

### Step 3: Wire in Container

```python
# kernel/container.py
from infrastructure.outgoing.sqs_queue_adapter import SQSQueueAdapter

# In Container.__init__:
self._queue = SQSQueueAdapter(region="us-east-1")
```

## Option B: RabbitMQ

### Step 1: Install

```bash
pip install pika
```

### Step 2: Create RabbitMQ Adapter

```python
# infrastructure/outgoing/rabbitmq_queue_adapter.py

import json
import uuid
import pika
from typing import Any, Optional, Dict
from rage_business_core.core_types.result import Result
from rage_business_core.interfaces.queue_port import QueueMessage


class RabbitMQQueueAdapter:
    """RabbitMQ queue adapter."""

    def __init__(self, host: str = "localhost", port: int = 5672):
        self._connection = pika.BlockingConnection(
            pika.ConnectionParameters(host=host, port=port)
        )
        self._channel = self._connection.channel()

    def send(self, queue_name: str, body: Any, attributes: Optional[Dict[str, str]] = None) -> Result:
        try:
            self._channel.queue_declare(queue=queue_name, durable=True)
            msg_id = str(uuid.uuid4())
            self._channel.basic_publish(
                exchange="",
                routing_key=queue_name,
                body=json.dumps(body),
                properties=pika.BasicProperties(
                    delivery_mode=2,  # persistent
                    message_id=msg_id,
                ),
            )
            return Result.ok(msg_id)
        except Exception as e:
            return Result.err(str(e))

    def receive(self, queue_name: str, max_messages: int = 1, wait_seconds: int = 0) -> Result:
        try:
            self._channel.queue_declare(queue=queue_name, durable=True)
            messages = []
            for _ in range(max_messages):
                method, properties, body = self._channel.basic_get(queue=queue_name, auto_ack=False)
                if method is None:
                    break
                messages.append(QueueMessage(
                    message_id=properties.message_id or str(uuid.uuid4()),
                    body=json.loads(body),
                    receipt_handle=str(method.delivery_tag),
                ))
            return Result.ok(messages)
        except Exception as e:
            return Result.err(str(e))

    def ack(self, queue_name: str, receipt_handle: str) -> Result:
        try:
            self._channel.basic_ack(delivery_tag=int(receipt_handle))
            return Result.ok(True)
        except Exception as e:
            return Result.err(str(e))
```

## Using Queues in Use Cases

```python
# application/use_cases/place_order.py

class PlaceOrderUseCase(UseCaseBase):
    def __init__(self, order_repo, queue: QueuePort, event_bus: EventBus):
        self._order_repo = order_repo
        self._queue = queue
        self._event_bus = event_bus

    def _execute(self, command):
        # Save order
        order = Order(id=..., ...)
        self._order_repo.save(order)

        # Send async tasks to queue
        self._queue.send("email-notifications", {
            "type": "order_confirmation",
            "order_id": order.id,
        })
        self._queue.send("inventory-updates", {
            "type": "reserve_items",
            "order_id": order.id,
            "items": command.items,
        })

        return Result.ok(order)
```

## Key Points

- Queue adapter implements the same `QueuePort` interface
- During development, `InMemoryQueue` works without any infrastructure
- Switch to SQS/RabbitMQ in production by changing the container
- Use cases don't know which queue implementation is used
