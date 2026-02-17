"""Base class for use cases. No external dependencies."""

from abc import ABC, abstractmethod
from typing import Any
from rage_business_core.core_types.result import Result
from rage_business_core.bases.command_base import CommandBase


class UseCaseBase(ABC):
    """Base for all use cases.

    Use cases orchestrate domain logic. They depend on ports (interfaces),
    never on concrete implementations.

    The execute() method:
    1. Validates the command (if it has a validate method)
    2. Calls _execute() with the validated command
    3. Returns a Result

    Override _execute() with your business logic.

    Example:
        class CreateUserUseCase(UseCaseBase):
            def __init__(self, user_repo: UserRepositoryPort, id_gen: IdGeneratorPort):
                self._user_repo = user_repo
                self._id_gen = id_gen

            def _execute(self, command: CreateUserCommand) -> Result:
                user = User(id=self._id_gen.generate(), name=command.name, email=command.email)
                return self._user_repo.save(user)
    """

    def execute(self, command: Any = None) -> Result:
        """Execute the use case with optional command validation.

        Args:
            command: Command or query DTO. If it has a validate() method,
                     validation runs first.

        Returns:
            Result[T, str] from _execute, or Result.err if validation fails.
        """
        if command is not None and hasattr(command, "validate"):
            validation = command.validate()
            if validation.is_err():
                return validation
        return self._execute(command)

    @abstractmethod
    def _execute(self, command: Any = None) -> Result:
        """Implement business logic here. Called after validation passes.

        Args:
            command: The validated command/query DTO.

        Returns:
            Result[T, str] with the outcome.
        """
        ...
