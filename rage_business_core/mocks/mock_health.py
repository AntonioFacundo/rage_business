"""Mock health check: verifies repos and ports respond. Implements HealthPort."""

from typing import Any, Callable, Dict, List
from rage_business_core.core_types.result import Result


class MockHealth:
    """Health check that pings registered repos and optional ports.

    Implements HealthPort. Add repos (and optionally ports) via register_repo/register_check.
    check() returns {"status": "healthy", "components": {...}} or err if any check fails.
    """

    def __init__(self) -> None:
        self._repos: List[tuple] = []  # (name, repo)
        self._checks: List[tuple] = []  # (name, callable)

    def register_repo(self, name: str, repo: Any) -> "MockHealth":
        """Register a repository for health check (get_all or get)."""
        self._repos.append((name, repo))
        return self

    def register_check(self, name: str, fn: Callable[[], Result]) -> "MockHealth":
        """Register a custom check fn() -> Result."""
        self._checks.append((name, fn))
        return self

    def check(self) -> Result[Dict[str, Any], str]:
        components = {}
        for name, repo in self._repos:
            try:
                if hasattr(repo, "get_all"):
                    r = repo.get_all()
                elif hasattr(repo, "get"):
                    r = repo.get("_health_ping_")
                else:
                    components[name] = "ok"
                    continue
                components[name] = "ok" if r.is_ok() else "error"
                if r.is_err():
                    return Result.err("Health check failed: %s" % name)
            except Exception as e:
                components[name] = str(e)
                return Result.err("Health check failed: %s - %s" % (name, e))
        for name, fn in self._checks:
            try:
                r = fn()
                components[name] = "ok" if r.is_ok() else "error"
                if r.is_err():
                    return Result.err("Health check failed: %s" % name)
            except Exception as e:
                components[name] = str(e)
                return Result.err("Health check failed: %s - %s" % (name, e))
        return Result.ok({"status": "healthy", "components": components})
