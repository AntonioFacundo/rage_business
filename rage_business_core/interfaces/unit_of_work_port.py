"""Unit of work (transactions) port. No implementation."""

from typing import Protocol
from rage_business_core.core_types.result import Result


class UnitOfWorkPort(Protocol):
    """Contract for transactions. Implementations in platform/adapters.

    Required methods:
        - begin() -> Result[None, str]
        - commit() -> Result[None, str]
        - rollback() -> Result[None, str]
        - __enter__()
        - __exit__(exc_type, exc_val, exc_tb)
    """

    def begin(self) -> Result[None, str]:
        """Start transaction."""
        raise NotImplementedError(f"{type(self).__name__} must implement begin()")

    def commit(self) -> Result[None, str]:
        """Commit transaction."""
        raise NotImplementedError(f"{type(self).__name__} must implement commit()")

    def rollback(self) -> Result[None, str]:
        """Rollback transaction."""
        raise NotImplementedError(f"{type(self).__name__} must implement rollback()")

    def __enter__(self):
        """Context manager: begin on enter."""
        raise NotImplementedError(f"{type(self).__name__} must implement __enter__()")

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager: commit if OK, rollback if error."""
        raise NotImplementedError(f"{type(self).__name__} must implement __exit__()")
