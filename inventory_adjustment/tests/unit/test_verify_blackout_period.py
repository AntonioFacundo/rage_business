"""Tests for VerifyBlackoutPeriodUseCase."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from datetime import datetime, time
from application.use_cases.verify_blackout_period import VerifyBlackoutPeriodUseCase
from tests.unit.mocks import MockClock, MockBlackoutConfig


def test_verify_blackout_outside_period():
    """Test: Outside blackout period returns False."""
    # Setup: 2 PM (blackout is 10 PM - 6 AM)
    clock = MockClock(datetime(2026, 1, 27, 14, 0, 0))
    blackout_config = MockBlackoutConfig()

    use_case = VerifyBlackoutPeriodUseCase(clock, blackout_config)
    result = use_case.execute()

    assert result.is_ok()
    assert result.unwrap() is False


def test_verify_blackout_during_period():
    """Test: During blackout period returns True."""
    # Setup: 11 PM (in blackout 10 PM - 6 AM)
    clock = MockClock(datetime(2026, 1, 27, 23, 0, 0))
    blackout_config = MockBlackoutConfig()

    use_case = VerifyBlackoutPeriodUseCase(clock, blackout_config)
    result = use_case.execute()

    assert result.is_ok()
    assert result.unwrap() is True


def test_verify_blackout_spans_midnight():
    """Test: Blackout period that spans midnight (e.g., 10 PM - 6 AM)."""
    from domain.entities.blackout_period import BlackoutPeriod

    # Setup: 2 AM (in blackout that spans midnight)
    clock = MockClock(datetime(2026, 1, 28, 2, 0, 0))
    blackout_config = MockBlackoutConfig(
        blackout_period=BlackoutPeriod(
            start_time=time(22, 0),  # 10 PM
            end_time=time(6, 0),     # 6 AM
        )
    )

    use_case = VerifyBlackoutPeriodUseCase(clock, blackout_config)
    result = use_case.execute()

    assert result.is_ok()
    assert result.unwrap() is True


def test_verify_blackout_normal_period():
    """Test: Normal blackout period (e.g., 10 AM - 2 PM)."""
    from domain.entities.blackout_period import BlackoutPeriod

    # Setup: 12 PM (in blackout 10 AM - 2 PM)
    clock = MockClock(datetime(2026, 1, 27, 12, 0, 0))
    blackout_config = MockBlackoutConfig(
        blackout_period=BlackoutPeriod(start_time=time(10, 0), end_time=time(14, 0))
    )

    use_case = VerifyBlackoutPeriodUseCase(clock, blackout_config)
    result = use_case.execute()

    assert result.is_ok()
    assert result.unwrap() is True
