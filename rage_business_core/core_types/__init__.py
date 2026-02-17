"""Core types: Result, Option, EventBase, ids, timestamp."""

from rage_business_core.core_types.result import Result
from rage_business_core.core_types.option import Option
from rage_business_core.core_types.event_base import EventBase
from rage_business_core.core_types.ids import is_valid_id, require_valid_id
from rage_business_core.core_types.timestamp import utc_now, to_iso8601
from rage_business_core.core_types.specification import Spec

__all__ = [
    "Result",
    "Option",
    "EventBase",
    "is_valid_id",
    "require_valid_id",
    "utc_now",
    "to_iso8601",
    "Spec",
]
