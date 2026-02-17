"""Use case: VerifyBlackoutPeriodUseCase. Deps: domain + ports only."""

from rage_business_core.core_types.result import Result
from rage_business_core.interfaces.clock_port import ClockPort
from application.ports.blackout_config_port import BlackoutConfigPort


class VerifyBlackoutPeriodUseCase:
    """Use case: VerifyBlackoutPeriod. Check if current time is in blackout period."""

    def __init__(self, clock: ClockPort, blackout_config: BlackoutConfigPort):
        """Inject clock and blackout config (ports only)."""
        self._clock = clock
        self._blackout_config = blackout_config

    def execute(self) -> Result[bool, str]:
        """Check if currently in blackout period. Returns Result[bool, str] where True = in blackout."""
        config_result = self._blackout_config.get_blackout_period()
        if config_result.is_err():
            return config_result

        blackout = config_result.unwrap()
        now = self._clock.now_utc()
        current_time = now.time()

        # Handle case where blackout spans midnight (e.g., 22:00 to 06:00)
        if blackout.start_time > blackout.end_time:
            # Blackout spans midnight
            in_blackout = current_time >= blackout.start_time or current_time < blackout.end_time
        else:
            # Normal case (e.g., 10:00 to 14:00)
            in_blackout = blackout.start_time <= current_time < blackout.end_time

        return Result.ok(in_blackout)
