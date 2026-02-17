"""Query service: combine repositories for read operations with relations (populate/include)."""

from typing import Any, Dict, List
from rage_business_core.core_types.result import Result


class QueryService:
    """Combines multiple repositories for read operations with relations.

    Convention: if Order has customer_id, include=["customer"] looks up the repo
    registered as "customer" using order.customer_id and attaches the result.

    Usage:
        qs = QueryService(order=order_repo, customer=customer_repo)
        result = qs.get_with_relations("order", "ord_1", include=["customer"])
        # -> {"entity": order, "customer": customer}
    """

    def __init__(self, **repos: Any) -> None:
        """Register repositories by name. E.g. order=order_repo, customer=customer_repo."""
        self._repos = dict(repos)

    def get_with_relations(
        self,
        repo_name: str,
        id: str,
        include: List[str],
    ) -> Result[Dict[str, Any], str]:
        """Get entity by id from repo_name and populate relations.

        include=["customer"] -> get entity, then get related via entity.customer_id
        from repo "customer". Returns dict with "entity" and relation keys.
        """
        if repo_name not in self._repos:
            return Result.err(f"Unknown repo: {repo_name}")

        repo = self._repos[repo_name]
        result = repo.get(id)
        if result.is_err():
            return result
        entity = result.unwrap()
        if entity is None:
            return Result.err(f"Entity not found: {repo_name}/{id}")

        out: Dict[str, Any] = {"entity": entity}

        for rel_name in include:
            if rel_name not in self._repos:
                continue
            # Convention: entity has {rel_name}_id attribute
            rel_id_attr = f"{rel_name}_id"
            rel_id = getattr(entity, rel_id_attr, None)
            if rel_id is None:
                out[rel_name] = None
                continue
            rel_repo = self._repos[rel_name]
            rel_result = rel_repo.get(rel_id)
            out[rel_name] = rel_result.unwrap() if rel_result.is_ok() else None

        return Result.ok(out)
