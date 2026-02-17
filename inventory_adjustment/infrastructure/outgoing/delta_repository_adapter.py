"""Outgoing adapter: DeltaRepository. TXT file storage for pending deltas.

Replace with SQLAlchemy, Django ORM, MongoDB, etc.
"""

from typing import List
from rage_business_core.core_types.result import Result
from rage_business_core.mocks.txt_file_repository import TxtFileRepository
from domain.entities.pending_delta import PendingDelta
from application.ports.delta_repository_port import DeltaRepositoryPort


class TxtFileDeltaRepository(DeltaRepositoryPort):
    """TXT file repository for pending deltas.

    Stores deltas in data/pending_deltas.txt as JSON lines.
    Replace with SQLAlchemy, Django ORM, MongoDB, etc.
    """

    def __init__(self, file_path: str = "data/pending_deltas.txt"):
        self._repo = TxtFileRepository(file_path, PendingDelta)

    def save(self, delta: PendingDelta) -> Result:
        """Save pending delta."""
        return self._repo.save(delta)

    def get_all_pending(self) -> Result:
        """Get all pending deltas."""
        return self._repo.get_all()

    def delete(self, delta_id: str) -> Result:
        """Delete processed delta."""
        return self._repo.delete(delta_id)

    def get_all(self) -> List[PendingDelta]:
        """Get all deltas (for display)."""
        result = self._repo.get_all()
        if result.is_ok():
            return result.unwrap()
        return []
