"""File storage port. No implementation."""

from typing import Protocol, List, Optional
from rage_business_core.core_types.result import Result


class FileStorePort(Protocol):
    """Contract for reading/writing files. Implementations in platform/adapters.

    Required methods:
        - exists(path) -> bool
        - read_text(path) -> Result[str, str]
        - write_text(path, content) -> Result[bool, str]
        - read_bytes(path) -> Result[bytes, str]
        - write_bytes(path, data) -> Result[bool, str]
        - delete(path) -> Result[bool, str]
        - list_files(directory, pattern?) -> Result[List[str], str]
    """

    def exists(self, path: str) -> bool:
        """Check if a file exists."""
        raise NotImplementedError(f"{type(self).__name__} must implement exists(path)")

    def read_text(self, path: str) -> Result[str, str]:
        """Read file as text."""
        raise NotImplementedError(f"{type(self).__name__} must implement read_text(path)")

    def write_text(self, path: str, content: str) -> Result[bool, str]:
        """Write file as text."""
        raise NotImplementedError(f"{type(self).__name__} must implement write_text(path, content)")

    def read_bytes(self, path: str) -> Result[bytes, str]:
        """Read file as bytes (images, PDFs, etc.)."""
        raise NotImplementedError(f"{type(self).__name__} must implement read_bytes(path)")

    def write_bytes(self, path: str, data: bytes) -> Result[bool, str]:
        """Write file as bytes (images, PDFs, etc.)."""
        raise NotImplementedError(f"{type(self).__name__} must implement write_bytes(path, data)")

    def delete(self, path: str) -> Result[bool, str]:
        """Delete a file."""
        raise NotImplementedError(f"{type(self).__name__} must implement delete(path)")

    def list_files(self, directory: str, pattern: Optional[str] = None) -> Result[List[str], str]:
        """List files in a directory, optionally filtered by glob pattern."""
        raise NotImplementedError(f"{type(self).__name__} must implement list_files(directory)")
