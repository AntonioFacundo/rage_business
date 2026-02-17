"""Domain/core errors. No external dependencies."""

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class CoreError:
    """Generic core error."""
    code: str
    message: str
    details: Optional[dict] = None

    def __str__(self) -> str:
        if self.details:
            return f"{self.code}: {self.message} | {self.details}"
        return f"{self.code}: {self.message}"
