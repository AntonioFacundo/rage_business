"""Persistence port. No implementation."""

from typing import Protocol, TypeVar, Optional, List, Dict, Any
from dataclasses import dataclass
from rage_business_core.core_types.result import Result
from rage_business_core.core_types.specification import Spec

T = TypeVar("T")


@dataclass(frozen=True)
class Page:
    """Paginated result wrapper."""
    items: list
    page: int
    page_size: int
    total_items: int
    total_pages: int

    @property
    def has_next(self) -> bool:
        return self.page < self.total_pages

    @property
    def has_previous(self) -> bool:
        return self.page > 1


class RepositoryPort(Protocol[T]):
    """Contract for generic repository. Implementations in infrastructure/adapters.

    Required methods:
        - get(id) -> Result[Optional[T], str]
        - save(entity) -> Result[T, str]
        - delete(id) -> Result[bool, str]
        - find_by(**criteria) -> Result[List[T], str]
        - find_paginated(page, page_size, **criteria) -> Result[Page, str]
        - count(**criteria) -> Result[int, str]
        - get_all() -> Result[List[T], str]
    """

    def get(self, id: str, *, include_deleted: bool = False) -> Result[Optional[T], str]:
        """Get entity by ID. include_deleted=True returns soft-deleted entities."""
        raise NotImplementedError(f"{type(self).__name__} must implement get(id: str)")

    def save(self, entity: T) -> Result[T, str]:
        """Save entity."""
        raise NotImplementedError(f"{type(self).__name__} must implement save(entity)")

    def delete(self, id: str) -> Result[bool, str]:
        """Delete entity by ID (hard delete)."""
        raise NotImplementedError(f"{type(self).__name__} must implement delete(id: str)")

    def soft_delete(self, id: str) -> Result[bool, str]:
        """Soft delete: mark as deleted (e.g. set _deleted_at). Excluded from queries unless include_deleted=True."""
        raise NotImplementedError(f"{type(self).__name__} must implement soft_delete(id: str)")

    def restore(self, id: str) -> Result[bool, str]:
        """Restore a soft-deleted entity."""
        raise NotImplementedError(f"{type(self).__name__} must implement restore(id: str)")

    def find_by(
        self,
        *,
        sort_by: Optional[str] = None,
        sort_order: str = "asc",
        include_deleted: bool = False,
        **criteria,
    ) -> Result[List[T], str]:
        """Find entities by criteria. include_deleted=True includes soft-deleted."""
        raise NotImplementedError(f"{type(self).__name__} must implement find_by(**criteria)")

    def find_paginated(
        self,
        page: int = 1,
        page_size: int = 20,
        *,
        sort_by: Optional[str] = None,
        sort_order: str = "asc",
        include_deleted: bool = False,
        **criteria,
    ) -> Result[Page, str]:
        """Find entities with pagination. include_deleted=True includes soft-deleted."""
        raise NotImplementedError(f"{type(self).__name__} must implement find_paginated(...)")

    def count(self, *, include_deleted: bool = False, **criteria) -> Result[int, str]:
        """Count entities matching criteria. include_deleted=True includes soft-deleted."""
        raise NotImplementedError(f"{type(self).__name__} must implement count(**criteria)")

    def get_all(self, *, include_deleted: bool = False) -> Result[List[T], str]:
        """Get all entities. include_deleted=True includes soft-deleted."""
        raise NotImplementedError(f"{type(self).__name__} must implement get_all()")

    def find_where(
        self,
        spec: Spec,
        *,
        sort_by: Optional[str] = None,
        sort_order: str = "asc",
        include_deleted: bool = False,
    ) -> Result[List[T], str]:
        """Find entities matching the specification. include_deleted=True includes soft-deleted."""
        raise NotImplementedError(f"{type(self).__name__} must implement find_where(spec)")

    def count_where(self, spec: Spec, *, include_deleted: bool = False) -> Result[int, str]:
        """Count entities matching the specification. include_deleted=True includes soft-deleted."""
        raise NotImplementedError(f"{type(self).__name__} must implement count_where(spec)")

    # Bulk operations

    def save_many(self, entities: List[T]) -> Result[int, str]:
        """Save multiple entities. Returns Result[count_saved, error]."""
        raise NotImplementedError(f"{type(self).__name__} must implement save_many(entities)")

    def delete_where(self, **criteria) -> Result[int, str]:
        """Delete all entities matching criteria. Returns Result[count_deleted, error]."""
        raise NotImplementedError(f"{type(self).__name__} must implement delete_where(**criteria)")

    def update_where(self, criteria: Dict[str, Any], updates: Dict[str, Any]) -> Result[int, str]:
        """Update fields on entities matching criteria. Returns Result[count_updated, error]."""
        raise NotImplementedError(f"{type(self).__name__} must implement update_where(criteria, updates)")
