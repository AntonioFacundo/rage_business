"""Async persistence port. No implementation."""

from typing import Protocol, TypeVar, Optional, List, Dict, Any
from rage_business_core.core_types.result import Result
from rage_business_core.interfaces.repository_port import Page

T = TypeVar("T")


class AsyncRepositoryPort(Protocol[T]):
    """Async contract for generic repository. Implementations in platform/adapters.

    Required methods (all async):
        - get(id) -> Result[Optional[T], str]
        - save(entity) -> Result[T, str]
        - delete(id) -> Result[bool, str]
        - find_by(**criteria) -> Result[List[T], str]
        - find_paginated(page, page_size, **criteria) -> Result[Page, str]
        - count(**criteria) -> Result[int, str]
        - get_all() -> Result[List[T], str]
        - save_many(entities) -> Result[int, str]
        - delete_where(**criteria) -> Result[int, str]

    Replace with: async SQLAlchemy, Motor (MongoDB), asyncpg, etc.
    """

    async def get(self, id: str) -> Result[Optional[T], str]:
        raise NotImplementedError(f"{type(self).__name__} must implement async get(id)")

    async def save(self, entity: T) -> Result[T, str]:
        raise NotImplementedError(f"{type(self).__name__} must implement async save(entity)")

    async def delete(self, id: str) -> Result[bool, str]:
        raise NotImplementedError(f"{type(self).__name__} must implement async delete(id)")

    async def find_by(self, **criteria) -> Result[List[T], str]:
        raise NotImplementedError(f"{type(self).__name__} must implement async find_by(**criteria)")

    async def find_paginated(self, page: int = 1, page_size: int = 20, **criteria) -> Result[Page, str]:
        raise NotImplementedError(f"{type(self).__name__} must implement async find_paginated()")

    async def count(self, **criteria) -> Result[int, str]:
        raise NotImplementedError(f"{type(self).__name__} must implement async count(**criteria)")

    async def get_all(self) -> Result[List[T], str]:
        raise NotImplementedError(f"{type(self).__name__} must implement async get_all()")

    async def save_many(self, entities: List[T]) -> Result[int, str]:
        raise NotImplementedError(f"{type(self).__name__} must implement async save_many(entities)")

    async def delete_where(self, **criteria) -> Result[int, str]:
        raise NotImplementedError(f"{type(self).__name__} must implement async delete_where(**criteria)")
