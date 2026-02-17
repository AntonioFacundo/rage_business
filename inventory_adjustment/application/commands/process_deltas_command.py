"""Command: ProcessDeltasCommand. Input DTO for use case."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ProcessDeltasCommand:
    """Command for ProcessPendingDeltas use case. No params needed - processes all."""

    pass
