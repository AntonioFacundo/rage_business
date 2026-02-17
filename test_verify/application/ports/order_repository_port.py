"""Port: OrderRepositoryPort. Contract for Order persistence."""

from typing import Protocol, Optional, List
from rage_business_core.core_types.result import Result
from rage_business_core.interfaces.repository_port import Page
from domain.entities.order import Order


class OrderRepositoryPort(Protocol):
    """Contract for Order repository. Implementations in platform/outgoing."""

    def get(self, id: str) -> Result[Optional[Order], str]:
        ...

    def save(self, entity: Order) -> Result[Order, str]:
        ...

    def delete(self, id: str) -> Result[bool, str]:
        ...

    def get_all(self) -> Result[List[Order], str]:
        ...

    def find_by(self, **criteria) -> Result[List[Order], str]:
        ...

    def find_paginated(self, page: int = 1, page_size: int = 20, **criteria) -> Result[Page, str]:
        ...

    def count(self, **criteria) -> Result[int, str]:
        ...
