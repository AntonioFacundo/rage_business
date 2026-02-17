# Tutorial 04: Adding WebSocket Support

## When to Use WebSockets

- Real-time notifications (order status updates, chat)
- Live dashboards (inventory levels, metrics)
- Collaborative editing
- Push updates (instead of client polling)

## Step 1: Install Dependencies

```bash
pip install fastapi uvicorn websockets
```

## Step 2: Create WebSocket Adapter

```python
# infrastructure/outgoing/websocket_notification_adapter.py

from typing import Dict, List, Any
from fastapi import WebSocket
from rage_business_core.core_types.result import Result


class WebSocketNotificationAdapter:
    """WebSocket adapter for real-time notifications."""

    def __init__(self):
        self._connections: Dict[str, WebSocket] = {}
        self._channels: Dict[str, List[str]] = {}

    async def connect(self, client_id: str, websocket: WebSocket, channel: str = "default"):
        await websocket.accept()
        self._connections[client_id] = websocket
        self._channels.setdefault(channel, []).append(client_id)

    async def disconnect(self, client_id: str):
        self._connections.pop(client_id, None)
        for ch_clients in self._channels.values():
            if client_id in ch_clients:
                ch_clients.remove(client_id)

    def send(self, client_id: str, message: Any) -> Result:
        # Note: This is sync. For async use, call send_async directly.
        if client_id not in self._connections:
            return Result.err(f"Client {client_id} not connected")
        # Store for later async send
        return Result.ok(True)

    async def send_async(self, client_id: str, message: dict):
        ws = self._connections.get(client_id)
        if ws:
            await ws.send_json(message)

    async def broadcast_async(self, message: dict, channel: str = "default"):
        clients = self._channels.get(channel, [])
        for client_id in clients:
            ws = self._connections.get(client_id)
            if ws:
                try:
                    await ws.send_json(message)
                except Exception:
                    pass

    def broadcast(self, message: Any, channel: str = None) -> Result:
        return Result.ok(len(self._connections))

    def is_connected(self, client_id: str) -> bool:
        return client_id in self._connections

    def get_connected_clients(self, channel: str = None) -> list:
        if channel:
            return self._channels.get(channel, [])
        return list(self._connections.keys())
```

## Step 3: Add WebSocket Routes

```python
# infrastructure/incoming/notifications_websocket.py

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from infrastructure.outgoing.websocket_notification_adapter import WebSocketNotificationAdapter

ws_manager = WebSocketNotificationAdapter()


def create_websocket_routes(app: FastAPI):

    @app.websocket("/ws/{client_id}")
    async def websocket_endpoint(websocket: WebSocket, client_id: str):
        await ws_manager.connect(client_id, websocket)
        try:
            while True:
                data = await websocket.receive_json()
                # Handle incoming messages
                if data.get("type") == "ping":
                    await ws_manager.send_async(client_id, {"type": "pong"})
        except WebSocketDisconnect:
            await ws_manager.disconnect(client_id)
```

## Step 4: Emit Events to WebSocket

Subscribe to domain events and broadcast via WebSocket:

```python
# In kernel/container.py
from domain.events.product_created import ProductCreated

def _setup_event_handlers(self):
    self._event_bus.subscribe(ProductCreated, self._on_product_created)

def _on_product_created(self, event: ProductCreated):
    # Broadcast to all connected clients
    import asyncio
    try:
        loop = asyncio.get_event_loop()
        loop.create_task(ws_manager.broadcast_async({
            "type": "product_created",
            "product_id": event.product_id,
            "name": event.name,
        }))
    except RuntimeError:
        pass  # No event loop running (console mode)
```

## Step 5: Test with JavaScript Client

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/client_1');

ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    console.log('Received:', data);
};

ws.onopen = () => {
    ws.send(JSON.stringify({ type: 'ping' }));
};
```

## Key Points

- WebSocket adapter implements the same `WebSocketPort` interface
- Domain events trigger WebSocket broadcasts
- Console mode still works (WebSocket is optional)
- The use cases don't know about WebSockets
