"""Middleware pipeline for cross-cutting concerns. No external dependencies."""

from abc import ABC, abstractmethod
from typing import Any, Callable, List
from rage_business_core.core_types.result import Result


class Middleware(ABC):
    """Base for middleware. Wraps use case execution with cross-cutting logic.

    Middleware can run code before and after use case execution,
    modify commands, handle errors, log, time, validate, authorize, etc.

    Example:
        class LoggingMiddleware(Middleware):
            def __init__(self, logger: LoggerPort):
                self._logger = logger

            def handle(self, command, next_fn):
                self._logger.info(f"Executing: {type(command).__name__}")
                result = next_fn(command)
                if result.is_ok():
                    self._logger.info(f"Success: {type(command).__name__}")
                else:
                    self._logger.error(f"Failed: {result.unwrap_err()}")
                return result

        class TimingMiddleware(Middleware):
            def handle(self, command, next_fn):
                import time
                start = time.time()
                result = next_fn(command)
                elapsed = time.time() - start
                print(f"{type(command).__name__} took {elapsed:.3f}s")
                return result

        class ValidationMiddleware(Middleware):
            def handle(self, command, next_fn):
                if hasattr(command, 'validate'):
                    validation = command.validate()
                    if validation.is_err():
                        return validation
                return next_fn(command)
    """

    @abstractmethod
    def handle(self, command: Any, next_fn: Callable[[Any], Result]) -> Result:
        """Process the command through this middleware.

        Args:
            command: The command/query DTO being executed.
            next_fn: Call this to pass execution to the next middleware (or use case).

        Returns:
            Result from next middleware/use case, or short-circuit with own Result.
        """
        ...


class MiddlewarePipeline:
    """Chains middleware around a use case execution.

    Example:
        pipeline = MiddlewarePipeline()
        pipeline.add(ValidationMiddleware())
        pipeline.add(LoggingMiddleware(logger))
        pipeline.add(TimingMiddleware())

        # Execute use case through pipeline
        result = pipeline.execute(command, use_case.execute)
    """

    def __init__(self) -> None:
        self._middlewares: List[Middleware] = []

    def add(self, middleware: Middleware) -> "MiddlewarePipeline":
        """Add middleware to the pipeline. Returns self for chaining."""
        self._middlewares.append(middleware)
        return self

    def execute(self, command: Any, final_fn: Callable[[Any], Result]) -> Result:
        """Execute command through the middleware chain, ending with final_fn.

        Args:
            command: The command/query DTO.
            final_fn: The use case's execute method (called last).

        Returns:
            Result from the pipeline execution.
        """
        def build_chain(index: int) -> Callable[[Any], Result]:
            if index >= len(self._middlewares):
                return final_fn
            middleware = self._middlewares[index]
            next_fn = build_chain(index + 1)
            return lambda cmd: middleware.handle(cmd, next_fn)

        chain = build_chain(0)
        return chain(command)

    def clear(self) -> None:
        """Remove all middleware."""
        self._middlewares.clear()
