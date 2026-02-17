"""In-memory event bus. No external dependencies."""

from typing import Callable, Dict, List, Type, Optional
from rage_business_core.core_types.event_base import EventBase
from rage_business_core.core_types.result import Result


class EventBus:
    """Subscribe/emit by event type. No external I/O.
    
    Handlers can cancel events (stop propagation).
    Order: interceptors first, then handlers by priority (higher first).
    """

    def __init__(self) -> None:
        self._handlers: Dict[Type[EventBase], List[tuple[int, int, Callable]]] = {}
        self._interceptors: Dict[Type[EventBase], List[Callable]] = {}
        self._token_counter = 0

    def subscribe(
        self,
        event_type: Type[EventBase],
        handler: Callable[[EventBase], None],
        priority: int = 0,
        intercept: bool = False,
    ) -> int:
        """Subscribe handler to an event type.
        
        Args:
            event_type: Event type (class).
            handler: Function that receives the event.
            priority: Priority (higher = first). Default 0.
            intercept: If True, runs before and can cancel.
        
        Returns:
            Token for unsubscribe.
        """
        self._token_counter += 1
        token = self._token_counter
        
        if intercept:
            self._interceptors.setdefault(event_type, []).append(handler)
        else:
            # Store (priority, token, handler) for sorting
            self._handlers.setdefault(event_type, []).append((priority, token, handler))
            # Sort by descending priority, then by token (registration order)
            self._handlers[event_type].sort(key=lambda x: (-x[0], x[1]))
        
        return token

    def unsubscribe(self, event_type: Type[EventBase], token: int) -> bool:
        """Unsubscribe handler by token.
        
        Returns:
            True if found and removed, False otherwise.
        """
        if event_type not in self._handlers:
            return False
        
        handlers = self._handlers[event_type]
        for i, (priority, t, handler) in enumerate(handlers):
            if t == token:
                handlers.pop(i)
                return True
        
        return False

    def emit(self, event: EventBase) -> Result[bool, str]:
        """Emit event to all subscribed handlers.
        
        Order:
        1. Interceptors (can cancel)
        2. Handlers by priority (higher first)
        
        If event is cancelled, propagation stops.
        
        Returns:
            Result.ok(True) if processed, Result.err if error.
        """
        if event.is_cancelled():
            return Result.ok(True)
        
        event_type = type(event)
        
        # 1. Execute interceptors first
        for handler in self._interceptors.get(event_type, []):
            try:
                handler(event)
            except Exception as e:
                return Result.err(str(e))
            
            if event.is_cancelled():
                return Result.ok(True)
        
        # 2. Execute handlers by priority
        for _, _, handler in self._handlers.get(event_type, []):
            try:
                handler(event)
            except Exception as e:
                return Result.err(str(e))
            
            if event.is_cancelled():
                break
        
        return Result.ok(True)

    def clear(self) -> None:
        """Clear all handlers (useful for tests)."""
        self._handlers.clear()
        self._interceptors.clear()
        self._token_counter = 0
