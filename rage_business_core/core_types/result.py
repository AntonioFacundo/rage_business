"""Result[T, E]: Ok(value) | Err(error). No external dependencies."""

from typing import TypeVar, Generic, Optional, Callable

T = TypeVar("T")
E = TypeVar("E")
U = TypeVar("U")


class Result(Generic[T, E]):
    """Result type. Never silent None."""

    __slots__ = ("_value", "_error", "_is_ok")

    def __init__(self, value: Optional[T] = None, error: Optional[E] = None, is_ok: bool = True):
        self._value = value
        self._error = error
        self._is_ok = is_ok

    @staticmethod
    def ok(value: T) -> "Result[T, E]":
        """Create Ok Result."""
        return Result(value=value, error=None, is_ok=True)

    @staticmethod
    def err(error: E) -> "Result[T, E]":
        """Create Err Result."""
        return Result(value=None, error=error, is_ok=False)

    def is_ok(self) -> bool:
        """Check if Ok."""
        return self._is_ok

    def is_err(self) -> bool:
        """Check if Err."""
        return not self._is_ok

    def unwrap(self) -> T:
        """Get value if Ok, raise exception if Err."""
        if not self._is_ok:
            raise ValueError(f"Result is Err: {self._error}")
        return self._value

    def unwrap_err(self) -> E:
        """Get error if Err, raise exception if Ok."""
        if self._is_ok:
            raise ValueError("Result is Ok")
        return self._error

    def unwrap_or(self, default: T) -> T:
        """Get value if Ok, return default if Err."""
        return self._value if self._is_ok else default

    def map(self, f: Callable[[T], U]) -> "Result[U, E]":
        """Apply function if Ok, keep error if Err."""
        if self._is_ok:
            return Result.ok(f(self._value))
        return Result.err(self._error)

    def map_err(self, f: Callable[[E], U]) -> "Result[T, U]":
        """Apply function to error if Err, keep value if Ok."""
        if self.is_err():
            return Result.err(f(self._error))
        return Result.ok(self._value)

    def and_then(self, f: Callable[[T], "Result[U, E]"]) -> "Result[U, E]":
        """Chain Result (flatMap)."""
        if self._is_ok:
            return f(self._value)
        return Result.err(self._error)

    def __repr__(self) -> str:
        if self._is_ok:
            return f"Result.ok({self._value!r})"
        return f"Result.err({self._error!r})"
