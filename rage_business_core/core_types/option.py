"""Option[T]: Some(value) | Nothing. No external dependencies."""

from typing import TypeVar, Generic, Optional, Callable

T = TypeVar("T")
U = TypeVar("U")


class Option(Generic[T]):
    """Explicit Option type."""

    __slots__ = ("_value", "_is_some")

    def __init__(self, value: Optional[T] = None, is_some: bool = True):
        self._value = value
        self._is_some = is_some

    @staticmethod
    def some(value: T) -> "Option[T]":
        """Create Some Option."""
        return Option(value=value, is_some=True)

    @staticmethod
    def nothing() -> "Option[T]":
        """Create Nothing Option."""
        return Option(value=None, is_some=False)

    def is_some(self) -> bool:
        """Check if Some."""
        return self._is_some

    def is_nothing(self) -> bool:
        """Check if Nothing."""
        return not self._is_some

    def unwrap(self) -> T:
        """Get value if Some, raise exception if Nothing."""
        if not self._is_some:
            raise ValueError("Option is Nothing")
        return self._value

    def unwrap_or(self, default: T) -> T:
        """Get value if Some, return default if Nothing."""
        return self._value if self._is_some else default

    def map(self, f: Callable[[T], U]) -> "Option[U]":
        """Apply function if Some, keep Nothing if Nothing."""
        if self._is_some:
            return Option.some(f(self._value))
        return Option.nothing()

    def and_then(self, f: Callable[[T], "Option[U]"]) -> "Option[U]":
        """Chain Option (flatMap)."""
        if self._is_some:
            return f(self._value)
        return Option.nothing()

    def __repr__(self) -> str:
        if self._is_some:
            return f"Option.some({self._value!r})"
        return "Option.nothing()"
