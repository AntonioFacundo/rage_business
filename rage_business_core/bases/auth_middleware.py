"""Authorization middleware. No external dependencies."""

from typing import Any, Callable, Optional
from rage_business_core.core_types.result import Result
from rage_business_core.bases.middleware import Middleware
from rage_business_core.bases.user_context import UserContext


class AuthMiddleware(Middleware):
    """Middleware that checks permissions before use case execution.

    If the command has a 'required_permission' attribute, the middleware
    verifies the user has that permission before allowing execution.

    Usage:
        # In command definition:
        @dataclass(frozen=True)
        class DeleteProductCommand(CommandBase):
            product_id: str
            required_permission: str = "product:delete"  # auto-checked

        # In pipeline setup:
        auth_mw = AuthMiddleware(auth_port, user_context)
        pipeline = MiddlewarePipeline()
        pipeline.add(auth_mw)
        result = pipeline.execute(command, use_case.execute)

    If no 'required_permission' on the command, the middleware passes through.
    """

    def __init__(self, auth_port, user_context: Optional[UserContext] = None) -> None:
        """Initialize with auth port and optional user context.

        Args:
            auth_port: AuthPort implementation for authorization checks.
            user_context: The current user. Can be set later via set_user().
        """
        self._auth = auth_port
        self._user_context = user_context

    def set_user(self, user_context: UserContext) -> None:
        """Set the current user context (e.g. after login)."""
        self._user_context = user_context

    def handle(self, command: Any, next_fn: Callable[[Any], Result]) -> Result:
        """Check permission if command requires it, then delegate to next."""
        required = getattr(command, "required_permission", None)

        if required is not None:
            if self._user_context is None:
                return Result.err("Authentication required: no user context")

            if self._user_context.has_role("superuser") or self._user_context.has_permission("*"):
                return next_fn(command)

            auth_result = self._auth.authorize(self._user_context, required)
            if auth_result.is_err():
                return auth_result

            is_authorized = auth_result.unwrap()
            if not is_authorized:
                return Result.err(
                    f"Permission denied: user '{self._user_context.user_id}' "
                    f"lacks permission '{required}'"
                )

        return next_fn(command)
