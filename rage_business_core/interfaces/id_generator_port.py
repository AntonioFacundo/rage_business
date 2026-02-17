"""ID generator port. No implementation."""

from typing import Protocol, TypeVar

T = TypeVar("T")  # typically str or UUID


class IdGeneratorPort(Protocol[T]):
    """Contract for generating IDs. Implementations in platform/adapters.

    Required methods:
        - generate() -> T

    For determinism: use RngPort internally instead of uuid.uuid4().
    """

    def generate(self) -> T:
        """Generate a unique ID."""
        raise NotImplementedError(f"{type(self).__name__} must implement generate()")
