"""Time utilities for the core. Only datetime stdlib."""

from datetime import datetime, timezone


def utc_now() -> datetime:
    """Get current UTC datetime."""
    return datetime.now(timezone.utc)


def to_iso8601(dt: datetime) -> str:
    """Convert datetime to ISO8601 string."""
    if dt.tzinfo:
        return dt.isoformat().replace("+00:00", "Z")
    return dt.isoformat() + "Z"
