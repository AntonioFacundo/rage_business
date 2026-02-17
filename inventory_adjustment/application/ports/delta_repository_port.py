"""Port: DeltaRepositoryPort. Contract for pending delta persistence."""

from typing import Protocol, List
from rage_business_core.core_types.result import Result
from domain.entities.pending_delta import PendingDelta


class DeltaRepositoryPort(Protocol):
    """Contract for pending delta repository. Implementations in infrastructure/outgoing.

    Required methods:
        - save(delta) -> Result[PendingDelta, str]
        - get_all_pending() -> Result[List[PendingDelta], str]
        - delete(delta_id) -> Result[bool, str]
    """

    def save(self, delta: PendingDelta) -> Result[PendingDelta, str]:
        """Save pending delta. Returns Result[PendingDelta, str]."""
        raise NotImplementedError(f"{type(self).__name__} must implement save(delta)")

    def get_all_pending(self) -> Result[List[PendingDelta], str]:
        """Get all pending deltas. Returns Result[List[PendingDelta], str]."""
        raise NotImplementedError(f"{type(self).__name__} must implement get_all_pending()")

    def delete(self, delta_id: str) -> Result[bool, str]:
        """Delete processed delta. Returns Result[bool, str]."""
        raise NotImplementedError(f"{type(self).__name__} must implement delete(delta_id)")
