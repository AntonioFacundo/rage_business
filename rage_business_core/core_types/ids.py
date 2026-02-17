"""ID validation. No external dependencies."""

import re
from typing import Optional

# Typical pattern: alphanumeric + underscore + dash, reasonable length
DEFAULT_ID_PATTERN = re.compile(r"^[a-zA-Z0-9_-]{1,128}$")


def is_valid_id(value: str, pattern: Optional[re.Pattern] = None) -> bool:
    """Check if an ID is valid according to the pattern."""
    if not value or not isinstance(value, str):
        return False
    pat = pattern or DEFAULT_ID_PATTERN
    return bool(pat.match(value))


def require_valid_id(value: str, name: str = "id", pattern: Optional[re.Pattern] = None) -> None:
    """Require that an ID is valid, raise exception if not."""
    if not is_valid_id(value, pattern):
        raise ValueError(f"Invalid {name}: {value!r}")
