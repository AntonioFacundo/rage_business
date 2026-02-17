"""Console logger: prints [LEVEL] message. Implements LoggerPort."""

from typing import Any


class ConsoleLogger:
    """Logger that prints to stdout with format [LEVEL] message.

    Implements LoggerPort. Replace with structlog or stdlib logging in production.
    """

    def debug(self, message: str, **kwargs: Any) -> None:
        extra = f" {kwargs}" if kwargs else ""
        print(f"[DEBUG] {message}{extra}")

    def info(self, message: str, **kwargs: Any) -> None:
        extra = f" {kwargs}" if kwargs else ""
        print(f"[INFO] {message}{extra}")

    def warn(self, message: str, **kwargs: Any) -> None:
        extra = f" {kwargs}" if kwargs else ""
        print(f"[WARN] {message}{extra}")

    def error(self, message: str, **kwargs: Any) -> None:
        extra = f" {kwargs}" if kwargs else ""
        print(f"[ERROR] {message}{extra}")
