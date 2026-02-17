"""User context for authentication/authorization. No external dependencies."""

from dataclasses import dataclass, field
from typing import List


@dataclass
class UserContext:
    """Represents the authenticated user making a request.

    Passed to use cases or middleware for authorization checks.

    Usage:
        ctx = UserContext(user_id="u1", roles=["admin"], permissions=["order:create", "product:delete"])

        if "admin" in ctx.roles:
            ...
        if ctx.has_permission("order:create"):
            ...
    """

    user_id: str
    roles: List[str] = field(default_factory=list)
    permissions: List[str] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)

    def has_role(self, role: str) -> bool:
        """Check if user has a specific role."""
        return role in self.roles

    def has_permission(self, permission: str) -> bool:
        """Check if user has a specific permission."""
        return permission in self.permissions

    def has_any_role(self, *roles: str) -> bool:
        """Check if user has any of the given roles."""
        return any(r in self.roles for r in roles)

    def has_any_permission(self, *permissions: str) -> bool:
        """Check if user has any of the given permissions."""
        return any(p in self.permissions for p in permissions)

    @property
    def is_anonymous(self) -> bool:
        return not self.user_id

    @staticmethod
    def anonymous() -> "UserContext":
        """Create an anonymous user context."""
        return UserContext(user_id="", roles=[], permissions=[])

    @staticmethod
    def superuser(user_id: str = "system") -> "UserContext":
        """Create a superuser context (all permissions)."""
        return UserContext(user_id=user_id, roles=["superuser"], permissions=["*"])
