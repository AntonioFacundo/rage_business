"""Use case: ListOrdersUseCase. Lists Orders with pagination."""

from rage_business_core.bases.use_case_base import UseCaseBase
from rage_business_core.core_types.result import Result
from application.queries.list_orders_query import ListOrdersQuery
from application.ports.order_repository_port import OrderRepositoryPort


class ListOrdersUseCase(UseCaseBase):
    """Lists Orders with optional pagination."""

    def __init__(self, repo: OrderRepositoryPort):
        self._repo = repo

    def _execute(self, query: ListOrdersQuery = None) -> Result:
        if query is None:
            return self._repo.get_all()
        if query.search:
            return self._repo.find_by(name=query.search)
        return self._repo.find_paginated(page=query.page, page_size=query.page_size)
