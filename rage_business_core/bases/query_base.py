"""Base class for queries (CQRS read side). No external dependencies."""

from dataclasses import dataclass
from rage_business_core.core_types.result import Result


@dataclass(frozen=True)
class QueryBase:
    """Base for all queries (read-side DTOs).

    Queries carry criteria for reading data. They never mutate state.
    Override validate() to add constraints.

    Example:
        @dataclass(frozen=True)
        class GetUserByIdQuery(QueryBase):
            user_id: str

            def validate(self) -> Result[bool, str]:
                if not self.user_id.strip():
                    return Result.err("user_id cannot be empty")
                return Result.ok(True)

        @dataclass(frozen=True)
        class ListUsersQuery(QueryBase):
            page: int = 1
            page_size: int = 20
            search: str = ""

            def validate(self) -> Result[bool, str]:
                if self.page < 1:
                    return Result.err("page must be >= 1")
                if self.page_size < 1 or self.page_size > 100:
                    return Result.err("page_size must be between 1 and 100")
                return Result.ok(True)
    """

    def validate(self) -> Result:
        """Validate the query. Override in subclasses.

        Returns:
            Result.ok(True) if valid, Result.err(message) if invalid.
        """
        return Result.ok(True)
