"""Command: CreateOrderCommand. Input DTO for creating a Order."""

from dataclasses import dataclass
from rage_business_core.bases.command_base import CommandBase
from rage_business_core.core_types.result import Result


@dataclass(frozen=True)
class CreateOrderCommand(CommandBase):
    """Command to create a new Order."""

    name: str
    # Add more fields as needed.

    def validate(self) -> Result:
        if not self.name or not self.name.strip():
            return Result.err("Order name cannot be empty")
        return Result.ok(True)
