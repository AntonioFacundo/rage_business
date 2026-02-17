"""File logger: writes JSON lines to a log file. Implements LoggerPort."""

import json
import os
from datetime import datetime, timezone
from typing import Any


def _utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class FileLogger:
    """Logger that writes JSON lines to a file (e.g. data/app.log).

    Each line: {"level": "info", "message": "...", "timestamp": "...", "data": {...}}
    Implements LoggerPort. Replace with structlog, loguru, or stdlib logging in production.
    """

    def __init__(self, file_path: str = "data/app.log") -> None:
        self._file_path = file_path
        dir_path = os.path.dirname(file_path)
        if dir_path:
            os.makedirs(dir_path, exist_ok=True)

    def _write(self, level: str, message: str, **kwargs: Any) -> None:
        try:
            record = {
                "level": level,
                "message": message,
                "timestamp": _utc_iso(),
                "data": dict(kwargs) if kwargs else {},
            }
            with open(self._file_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(record, default=str, ensure_ascii=False) + "\n")
        except Exception:
            pass  # avoid breaking app if log write fails

    def debug(self, message: str, **kwargs: Any) -> None:
        self._write("debug", message, **kwargs)

    def info(self, message: str, **kwargs: Any) -> None:
        self._write("info", message, **kwargs)

    def warn(self, message: str, **kwargs: Any) -> None:
        self._write("warn", message, **kwargs)

    def error(self, message: str, **kwargs: Any) -> None:
        self._write("error", message, **kwargs)
