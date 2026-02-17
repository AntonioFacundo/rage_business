"""Outgoing adapter: BlackoutConfigAdapter. Implements BlackoutConfigPort."""

from datetime import time
from rage_business_core.core_types.result import Result
from domain.entities.blackout_period import BlackoutPeriod
from application.ports.blackout_config_port import BlackoutConfigPort


class InMemoryBlackoutConfigAdapter(BlackoutConfigPort):
    """In-memory implementation. Replace with config file/DB in production."""

    def __init__(self, blackout_period: BlackoutPeriod = None):
        """Initialize with blackout period. Default: 10 PM - 6 AM."""
        if blackout_period is None:
            self._blackout_period = BlackoutPeriod(
                start_time=time(22, 0),  # 10 PM
                end_time=time(6, 0),     # 6 AM
            )
        else:
            self._blackout_period = blackout_period

    def get_blackout_period(self) -> Result[BlackoutPeriod, str]:
        """Get configured blackout period."""
        return Result.ok(self._blackout_period)

    def set_blackout_period(self, period: BlackoutPeriod):
        """Update blackout period (for testing/config changes)."""
        self._blackout_period = period


# Example file-based implementation (commented):
# class FileBlackoutConfigAdapter(BlackoutConfigPort):
#     """File-based implementation. Reads from config file."""
#
#     def __init__(self, config_path: str):
#         self._config_path = config_path
#
#     def get_blackout_period(self) -> Result[BlackoutPeriod, str]:
#         try:
#             with open(self._config_path) as f:
#                 config = json.load(f)
#             period = BlackoutPeriod(
#                 start_time=time.fromisoformat(config["start_time"]),
#                 end_time=time.fromisoformat(config["end_time"])
#             )
#             return Result.ok(period)
#         except Exception as e:
#             return Result.err(str(e))
#
# Example DB-based implementation (commented):
# class DatabaseBlackoutConfigAdapter(BlackoutConfigPort):
#     """Database implementation. Reads from settings table."""
#
#     def __init__(self, session: Session):
#         self._session = session
#
#     def get_blackout_period(self) -> Result[BlackoutPeriod, str]:
#         try:
#             setting = self._session.query(Setting).filter_by(key="blackout_period").first()
#             if not setting:
#                 return Result.err("Blackout period not configured")
#             config = json.loads(setting.value)
#             period = BlackoutPeriod(
#                 start_time=time.fromisoformat(config["start_time"]),
#                 end_time=time.fromisoformat(config["end_time"])
#             )
#             return Result.ok(period)
#         except Exception as e:
#             return Result.err(str(e))
