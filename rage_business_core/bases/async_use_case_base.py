"""Async base class for use cases. No external dependencies."""

from abc import ABC, abstractmethod
from typing import Any
from rage_business_core.core_types.result import Result


class AsyncUseCaseBase(ABC):
    """Async base for use cases that need non-blocking execution.

    Same pattern as UseCaseBase but with async/await.
    Use when your use case calls async ports (AsyncRepositoryPort, AsyncHttpClientPort, etc.)

    The execute() method:
    1. Validates the command (sync - validation is always fast)
    2. Calls _execute() with the validated command (async)
    3. Returns a Result

    Override _execute() with your async business logic.

    Example:
        class FetchExternalDataUseCase(AsyncUseCaseBase):
            def __init__(self, http_client: AsyncHttpClientPort):
                self._http = http_client

            async def _execute(self, command: FetchDataCommand) -> Result:
                response = await self._http.get(command.url)
                if response.is_err():
                    return response
                return Result.ok(response.unwrap().body)
    """

    async def execute(self, command: Any = None) -> Result:
        """Execute the use case with optional command validation.

        Validation is synchronous (always fast).
        Business logic (_execute) is async.
        """
        if command is not None and hasattr(command, "validate"):
            validation = command.validate()
            if validation.is_err():
                return validation
        return await self._execute(command)

    @abstractmethod
    async def _execute(self, command: Any = None) -> Result:
        """Implement async business logic here. Called after validation passes."""
        ...
