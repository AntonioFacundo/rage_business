"""Composable query specifications for repository find_where/count_where.

Use Spec to build complex predicates without coupling to SQL or storage.
Records are passed as dicts (e.g. from JSON); matches(record) returns True/False.
"""

from typing import Any, Callable, List, Optional


class Spec:
    """Composable query specification. Use static methods to build, then matches(record)."""

    def __init__(self, predicate: Callable[[dict], bool]) -> None:
        self._predicate = predicate

    def matches(self, record: dict) -> bool:
        """Return True if the record satisfies this specification."""
        return self._predicate(record)

    @staticmethod
    def eq(field: str, value: Any) -> "Spec":
        """field == value."""
        return Spec(lambda r: r.get(field) == value)

    @staticmethod
    def gt(field: str, value: Any) -> "Spec":
        """field > value."""
        return Spec(lambda r: r.get(field) is not None and r.get(field) > value)

    @staticmethod
    def lt(field: str, value: Any) -> "Spec":
        """field < value."""
        return Spec(lambda r: r.get(field) is not None and r.get(field) < value)

    @staticmethod
    def gte(field: str, value: Any) -> "Spec":
        """field >= value."""
        return Spec(lambda r: r.get(field) is not None and r.get(field) >= value)

    @staticmethod
    def lte(field: str, value: Any) -> "Spec":
        """field <= value."""
        return Spec(lambda r: r.get(field) is not None and r.get(field) <= value)

    @staticmethod
    def contains(field: str, value: str) -> "Spec":
        """field contains value (substring, for strings)."""
        return Spec(
            lambda r: (
                r.get(field) is not None
                and isinstance(r.get(field), str)
                and value in r.get(field)
            )
        )

    @staticmethod
    def in_list(field: str, values: List[Any]) -> "Spec":
        """field in values."""
        return Spec(lambda r: r.get(field) in values)

    @staticmethod
    def and_(*specs: "Spec") -> "Spec":
        """All specs must match."""
        if not specs:
            return Spec(lambda r: True)

        def pred(r: dict) -> bool:
            return all(s.matches(r) for s in specs)

        return Spec(pred)

    @staticmethod
    def or_(*specs: "Spec") -> "Spec":
        """At least one spec must match."""
        if not specs:
            return Spec(lambda r: False)

        def pred(r: dict) -> bool:
            return any(s.matches(r) for s in specs)

        return Spec(pred)

    @staticmethod
    def not_(spec: "Spec") -> "Spec":
        """Negate the spec."""
        return Spec(lambda r: not spec.matches(r))
