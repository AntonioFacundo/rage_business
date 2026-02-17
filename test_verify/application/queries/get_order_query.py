"""Query: GetOrderQuery. Gets a single Order by ID."""

from dataclasses import dataclass
from rage_business_core.bases.query_base import QueryBase
from rage_business_core.core_types.result import Result


@dataclass(frozen=True)
class GetOrderQuery(QueryBase):
    """Query to get a Order by ID."""

    order_id: str

    def validate(self) -> Result:
        if not self.order_id or not self.order_id.strip():
            return Result.err("order_id cannot be empty")
        return Result.ok(True)
