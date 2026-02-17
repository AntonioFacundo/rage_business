"""Base class for commands (input DTOs). No external dependencies."""

from dataclasses import dataclass
from rage_business_core.core_types.result import Result


@dataclass(frozen=True)
class CommandBase:
    """Base for all commands (input DTOs for use cases).

    Commands carry data needed to execute a use case.
    Override validate() to add domain-specific validation rules.

    Example:
        @dataclass(frozen=True)
        class CreateUserCommand(CommandBase):
            name: str
            email: str

            def validate(self) -> Result[bool, str]:
                if not self.name.strip():
                    return Result.err("Name cannot be empty")
                if "@" not in self.email:
                    return Result.err("Invalid email format")
                return Result.ok(True)
    """

    def validate(self) -> Result:
        """Validate the command. Override in subclasses.

        Returns:
            Result.ok(True) if valid, Result.err(message) if invalid.
        """
        return Result.ok(True)
