"""Authentication/authorization port. No implementation."""

from typing import Protocol
from rage_business_core.core_types.result import Result
from rage_business_core.bases.user_context import UserContext


class AuthPort(Protocol):
    """Contract for authentication and authorization. Implementations in platform/outgoing.

    Required methods:
        - authenticate(token) -> Result[UserContext, str]
        - authorize(user_context, permission) -> Result[bool, str]

    Replace with: JWT decoder, OAuth2, session-based auth, API key validation, etc.
    """

    def authenticate(self, token: str) -> Result:
        """Authenticate a token/credential. Returns Result[UserContext, str].

        Args:
            token: Authentication token (JWT, session ID, API key, etc.)

        Returns:
            Result.ok(UserContext) if valid, Result.err(message) if invalid.
        """
        raise NotImplementedError(f"{type(self).__name__} must implement authenticate(token)")

    def authorize(self, user_context: UserContext, permission: str) -> Result:
        """Check if user has a specific permission. Returns Result[bool, str].

        Args:
            user_context: The authenticated user.
            permission: Permission string (e.g. "order:create", "product:delete").

        Returns:
            Result.ok(True) if authorized, Result.ok(False) if not, Result.err on error.
        """
        raise NotImplementedError(f"{type(self).__name__} must implement authorize(user_context, permission)")
