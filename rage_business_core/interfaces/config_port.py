"""Configuration port. No implementation."""

from typing import Protocol, List, Optional
from rage_business_core.core_types.result import Result


class ConfigPort(Protocol):
    """Contract for environment/config access. Implementations in infrastructure.

    Required methods:
        - get(key, default?) -> str
        - get_int(key, default?) -> int
        - get_bool(key, default?) -> bool
        - get_list(key, default?) -> List[str]
        - require(key) -> Result[str, str]
    """

    def get(self, key: str, default: Optional[str] = None) -> str:
        """Get string value. Returns default if key missing."""
        raise NotImplementedError(f"{type(self).__name__} must implement get(key)")

    def get_int(self, key: str, default: Optional[int] = None) -> int:
        """Get integer value. Returns default if key missing or not int."""
        raise NotImplementedError(f"{type(self).__name__} must implement get_int(key)")

    def get_bool(self, key: str, default: Optional[bool] = None) -> bool:
        """Get boolean value (true/1/yes). Returns default if key missing."""
        raise NotImplementedError(f"{type(self).__name__} must implement get_bool(key)")

    def get_list(self, key: str, default: Optional[List[str]] = None) -> List[str]:
        """Get list of strings (e.g. comma-separated). Returns default if key missing."""
        raise NotImplementedError(f"{type(self).__name__} must implement get_list(key)")

    def require(self, key: str) -> Result[str, str]:
        """Get required key. Returns Result.err if missing."""
        raise NotImplementedError(f"{type(self).__name__} must implement require(key)")
