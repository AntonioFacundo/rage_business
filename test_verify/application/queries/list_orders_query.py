"""Query: ListOrdersQuery. Lists Orders with pagination."""

from dataclasses import dataclass
from rage_business_core.bases.query_base import QueryBase
from rage_business_core.core_types.result import Result


@dataclass(frozen=True)
class ListOrdersQuery(QueryBase):
    """Query to list Orders with pagination and optional search."""

    page: int = 1
    page_size: int = 20
    search: str = ""

    def validate(self) -> Result:
        if self.page < 1:
            return Result.err("page must be >= 1")
        if self.page_size < 1 or self.page_size > 100:
            return Result.err("page_size must be between 1 and 100")
        return Result.ok(True)
