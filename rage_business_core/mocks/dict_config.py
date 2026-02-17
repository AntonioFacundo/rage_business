"""Dict-based configuration. Implements ConfigPort for dev/test."""

from typing import Dict, List, Optional
from rage_business_core.core_types.result import Result


class DictConfig:
    """Configuration backed by a dict (e.g. for tests or default dev config).

    Implements ConfigPort. In production replace with EnvConfig reading os.environ.
    """

    def __init__(self, data: Optional[Dict[str, str]] = None) -> None:
        self._data = dict(data) if data is not None else {}

    def get(self, key: str, default: Optional[str] = None) -> str:
        value = self._data.get(key)
        return value if value is not None else (default or "")

    def get_int(self, key: str, default: Optional[int] = None) -> int:
        raw = self._data.get(key)
        if raw is None:
            return default if default is not None else 0
        try:
            return int(raw)
        except ValueError:
            return default if default is not None else 0

    def get_bool(self, key: str, default: Optional[bool] = None) -> bool:
        raw = self._data.get(key)
        if raw is None:
            return default if default is not None else False
        return str(raw).lower() in ("true", "1", "yes", "on")

    def get_list(self, key: str, default: Optional[List[str]] = None) -> List[str]:
        raw = self._data.get(key)
        if raw is None:
            return default if default is not None else []
        return [s.strip() for s in str(raw).split(",") if s.strip()]

    def require(self, key: str) -> Result[str, str]:
        if key not in self._data or self._data[key] is None:
            return Result.err(f"Required config key missing: {key}")
        return Result.ok(self._data[key])
