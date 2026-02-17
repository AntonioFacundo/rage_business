"""Logging port. No implementation."""

from typing import Protocol, Any


class LoggerPort(Protocol):
    """Contract for logging. Implementations in platform/adapters.

    Required methods:
        - debug(message, **kwargs) -> None
        - info(message, **kwargs) -> None
        - warn(message, **kwargs) -> None
        - error(message, **kwargs) -> None
    """

    def debug(self, message: str, **kwargs: Any) -> None:
        """Debug level log."""
        raise NotImplementedError(f"{type(self).__name__} must implement debug(message)")

    def info(self, message: str, **kwargs: Any) -> None:
        """Info level log."""
        raise NotImplementedError(f"{type(self).__name__} must implement info(message)")

    def warn(self, message: str, **kwargs: Any) -> None:
        """Warning level log."""
        raise NotImplementedError(f"{type(self).__name__} must implement warn(message)")

    def error(self, message: str, **kwargs: Any) -> None:
        """Error level log."""
        raise NotImplementedError(f"{type(self).__name__} must implement error(message)")
