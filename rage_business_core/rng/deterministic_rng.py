"""Simple deterministic RNG (LCG). For production, consider something better (PCG, etc.)."""

from typing import Sequence, TypeVar
from rage_business_core.interfaces.rng_port import RngPort

T = TypeVar("T")


class DeterministicRng:
    """Deterministic RNG using Linear Congruential Generator (LCG).
    
    Same seed → same sequence.
    Useful for tests and deterministic replay.
    
    For production with better quality, consider PCG or similar.
    """

    def __init__(self):
        self._seed = 0
        self._state = 0

    def seed(self, value: int) -> None:
        """Set seed. Same seed → same sequence."""
        self._seed = value
        self._state = value

    def get_seed(self) -> int:
        """Get current seed (useful for replay)."""
        return self._seed

    def randint(self, min: int, max: int) -> int:
        """Random integer in [min, max] (inclusive)."""
        if min > max:
            raise ValueError(f"min ({min}) > max ({max})")
        
        # LCG: Linear Congruential Generator
        # Typical parameters (used in glibc)
        self._state = (self._state * 1103515245 + 12345) & 0x7fffffff
        
        # Map to range [min, max]
        range_size = max - min + 1
        return min + (self._state % range_size)

    def random(self) -> float:
        """Random float in [0.0, 1.0)."""
        self._state = (self._state * 1103515245 + 12345) & 0x7fffffff
        return self._state / 0x7fffffff

    def choice(self, sequence: Sequence[T]) -> T:
        """Choose random element from sequence."""
        if not sequence:
            raise ValueError("Sequence is empty")
        idx = self.randint(0, len(sequence) - 1)
        return sequence[idx]

    def shuffle(self, sequence: list) -> None:
        """Shuffle list in-place using deterministic Fisher-Yates shuffle."""
        for i in range(len(sequence) - 1, 0, -1):
            j = self.randint(0, i)
            sequence[i], sequence[j] = sequence[j], sequence[i]

    def sample(self, population: Sequence[T], k: int) -> list[T]:
        """Sample k elements without replacement."""
        if k > len(population):
            raise ValueError(f"Sample size ({k}) larger than population ({len(population)})")
        
        # Create copy of indices and shuffle
        indices = list(range(len(population)))
        self.shuffle(indices)
        
        # Return first k elements
        return [population[indices[i]] for i in range(k)]
