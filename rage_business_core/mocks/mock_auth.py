"""Mock auth: always authorizes (configurable for tests).

Replace with: JWT decoder, OAuth2, database-backed auth, etc.
"""

from rage_business_core.core_types.result import Result
from rage_business_core.bases.user_context import UserContext


class MockAuth:
    """Mock authentication/authorization for development and testing.

    By default, authorizes everything. Configure to deny for testing.

    Usage:
        auth = MockAuth()
        auth.set_user("user1", roles=["admin"], permissions=["order:create"])

        result = auth.authenticate("any-token")
        ctx = result.unwrap()  # UserContext(user_id="user1", ...)

        result = auth.authorize(ctx, "order:create")
        assert result.unwrap() is True

    Testing denials:
        auth.deny_permission("product:delete")
        result = auth.authorize(ctx, "product:delete")
        assert result.unwrap() is False
    """

    def __init__(self) -> None:
        self._users: dict = {}
        self._default_user = UserContext(
            user_id="dev_user",
            roles=["admin"],
            permissions=["*"],
        )
        self._denied_permissions: set = set()
        self._should_fail_auth = False
        self._fail_message = "Authentication failed"

    def set_user(self, user_id: str, roles: list = None, permissions: list = None) -> None:
        """Configure a user for authentication."""
        self._default_user = UserContext(
            user_id=user_id,
            roles=roles or [],
            permissions=permissions or [],
        )

    def set_users(self, users: dict) -> None:
        """Configure multiple users. Keys are tokens, values are UserContext."""
        self._users = users

    def deny_permission(self, permission: str) -> None:
        """Deny a specific permission (for testing)."""
        self._denied_permissions.add(permission)

    def allow_permission(self, permission: str) -> None:
        """Re-allow a denied permission."""
        self._denied_permissions.discard(permission)

    def set_should_fail(self, should_fail: bool, message: str = "Authentication failed") -> None:
        """Make authenticate() fail (for testing error handling)."""
        self._should_fail_auth = should_fail
        self._fail_message = message

    def authenticate(self, token: str) -> Result:
        """Authenticate token. Returns Result[UserContext, str]."""
        if self._should_fail_auth:
            return Result.err(self._fail_message)
        if token in self._users:
            return Result.ok(self._users[token])
        return Result.ok(self._default_user)

    def authorize(self, user_context: UserContext, permission: str) -> Result:
        """Check permission. Returns Result[bool, str]."""
        if permission in self._denied_permissions:
            return Result.ok(False)
        if user_context.has_permission("*"):
            return Result.ok(True)
        return Result.ok(user_context.has_permission(permission))
