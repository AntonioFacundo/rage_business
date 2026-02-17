"""Use case: GetOrderUseCase. Gets a Order by ID."""

from rage_business_core.bases.use_case_base import UseCaseBase
from rage_business_core.core_types.result import Result
from application.queries.get_order_query import GetOrderQuery
from application.ports.order_repository_port import OrderRepositoryPort


class GetOrderUseCase(UseCaseBase):
    """Gets a single Order by ID."""

    def __init__(self, repo: OrderRepositoryPort):
        self._repo = repo

    def _execute(self, query: GetOrderQuery) -> Result:
        result = self._repo.get(query.order_id)
        if result.is_ok() and result.unwrap() is None:
            return Result.err(f"Order with id '{query.order_id}' not found")
        return result
