"""Domain entity: Order. No external deps."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Order:
    """Entity: Order."""

    id: str
    name: str
    # Add more domain fields below.
