"""Deterministic RNG port. No implementation."""

from typing import Protocol, TypeVar, Sequence

T = TypeVar("T")


class RngPort(Protocol):
    """Contract for deterministic RNG. Same seed -> same sequence.

    Required methods:
        - seed(value) -> None
        - randint(min, max) -> int
        - random() -> float
        - choice(sequence) -> T
        - shuffle(sequence) -> None
        - sample(population, k) -> list[T]

    Implementations in platform/adapters.
    For reproducibility: always use RngPort, never random/uuid directly.
    """

    def seed(self, value: int) -> None:
        """Set seed. Same seed -> same sequence."""
        raise NotImplementedError(f"{type(self).__name__} must implement seed(value)")

    def randint(self, min: int, max: int) -> int:
        """Random integer in [min, max] (inclusive)."""
        raise NotImplementedError(f"{type(self).__name__} must implement randint(min, max)")

    def random(self) -> float:
        """Random float in [0.0, 1.0)."""
        raise NotImplementedError(f"{type(self).__name__} must implement random()")

    def choice(self, sequence: Sequence[T]) -> T:
        """Choose random element from sequence."""
        raise NotImplementedError(f"{type(self).__name__} must implement choice(sequence)")

    def shuffle(self, sequence: list) -> None:
        """Shuffle list in-place."""
        raise NotImplementedError(f"{type(self).__name__} must implement shuffle(sequence)")

    def sample(self, population: Sequence[T], k: int) -> list[T]:
        """Sample k elements without replacement."""
        raise NotImplementedError(f"{type(self).__name__} must implement sample(population, k)")
