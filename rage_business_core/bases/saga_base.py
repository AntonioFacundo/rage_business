"""Saga pattern: sequential steps with compensation on failure."""

from abc import ABC
from typing import Callable, List, Tuple
from dataclasses import dataclass
from rage_business_core.core_types.result import Result


@dataclass
class SagaStep:
    """Single step: action and optional compensation if a later step fails."""

    name: str
    action: Callable[[], Result]
    compensation: Callable[[], Result]


class SagaBase(ABC):
    """Execute steps in order; on first failure, run compensations in reverse order."""

    def __init__(self) -> None:
        self._steps: List[SagaStep] = []

    def add_step(self, name: str, action: Callable[[], Result], compensation: Callable[[], Result]) -> "SagaBase":
        """Add a step. Compensation is called if a later step fails."""
        self._steps.append(SagaStep(name=name, action=action, compensation=compensation))
        return self

    def execute(self) -> Result:
        """Run all steps; on failure, run compensations in reverse order."""
        completed: List[SagaStep] = []
        for step in self._steps:
            result = step.action()
            if result.is_err():
                # Compensate in reverse order
                for s in reversed(completed):
                    s.compensation()
                return result
            completed.append(step)
        return Result.ok(True)
