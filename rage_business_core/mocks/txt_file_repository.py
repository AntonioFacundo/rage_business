"""TXT file repository: stores entities as JSON lines in .txt files.

This is the default "database" for rage projects. Each entity type
gets its own file. Each line is a JSON object.

File format (data/products.txt):
    {"id": "1", "name": "Widget", "quantity": 10}
    {"id": "2", "name": "Gadget", "quantity": 5}

Supports nested dataclasses (e.g. Order with List[OrderItem]).
Replace with: SQLAlchemy, Django ORM, MongoDB, etc.
"""

import json
import os
import math
from dataclasses import asdict, fields, is_dataclass, MISSING
from datetime import datetime, timezone
from typing import (
    TypeVar, Type, Optional, List, Any, Dict, Set,
    get_type_hints, get_origin, get_args, Union,
)
from rage_business_core.core_types.result import Result
from rage_business_core.core_types.specification import Spec
from rage_business_core.interfaces.repository_port import Page

T = TypeVar("T")


class TxtFileRepository:
    """Repository that stores entities as JSON lines in a .txt file.

    Works with any @dataclass entity that has an 'id' field.
    Automatically reconstructs nested dataclasses from JSON.

    Usage:
        repo = TxtFileRepository("data/users.txt", User)
        repo.save(User(id="1", name="Alice", email="alice@example.com"))
        user = repo.get("1").unwrap()
        all_users = repo.get_all().unwrap()

    Nested dataclass example:
        @dataclass
        class OrderItem:
            product_id: str
            quantity: int

        @dataclass
        class Order:
            id: str
            items: List[OrderItem]   # <-- auto-reconstructed from JSON
            total: float

        repo = TxtFileRepository("data/orders.txt", Order)
    """

    def __init__(self, file_path: str, entity_class: Type[T]) -> None:
        self._file_path = file_path
        self._entity_class = entity_class
        self._hints = None  # lazy-loaded type hints
        self._indexed_fields: Set[str] = set()
        self._ensure_file()

    def _ensure_file(self) -> None:
        dir_path = os.path.dirname(self._file_path)
        if dir_path:
            os.makedirs(dir_path, exist_ok=True)
        if not os.path.exists(self._file_path):
            with open(self._file_path, "w", encoding="utf-8") as f:
                pass

    def _get_hints(self) -> Dict[str, Any]:
        if self._hints is None:
            try:
                self._hints = get_type_hints(self._entity_class)
            except Exception:
                self._hints = {}
        return self._hints

    def _read_all_raw(self) -> List[Dict[str, Any]]:
        records = []
        try:
            with open(self._file_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        records.append(json.loads(line))
        except (json.JSONDecodeError, IOError):
            pass
        return records

    def _write_all_raw(self, records: List[Dict[str, Any]]) -> None:
        with open(self._file_path, "w", encoding="utf-8") as f:
            for record in records:
                f.write(json.dumps(record, default=str, ensure_ascii=False) + "\n")

    def add_index(self, field_name: str) -> None:
        """Maintain an index on field_name for O(1) lookup in find_by(field_name=value)."""
        self._indexed_fields.add(field_name)

    def _build_indices(self, records: List[Dict[str, Any]]) -> Dict[str, Dict[Any, List[int]]]:
        """Build { field -> { value -> [indices] } } for indexed fields. Rebuilt when reading."""
        idx: Dict[str, Dict[Any, List[int]]] = {f: {} for f in self._indexed_fields}
        for i, r in enumerate(records):
            for field in self._indexed_fields:
                v = r.get(field)
                key = (v if not isinstance(v, dict) else json.dumps(v, sort_keys=True, default=str))
                if key not in idx[field]:
                    idx[field][key] = []
                idx[field][key].append(i)
        return idx

    # ------------------------------------------------------------------
    # Nested dataclass reconstruction
    # ------------------------------------------------------------------

    def _reconstruct(self, value: Any, hint: Any) -> Any:
        """Recursively reconstruct a value based on its type hint."""
        if value is None:
            return None

        # Unwrap Optional[X] -> X
        origin = get_origin(hint)
        if origin is Union:
            args = get_args(hint)
            non_none = [a for a in args if a is not type(None)]
            if len(non_none) == 1:
                return self._reconstruct(value, non_none[0])

        # List[X] -> reconstruct each element
        if origin is list:
            args = get_args(hint)
            if args and isinstance(value, list):
                inner = args[0]
                return [self._reconstruct(item, inner) for item in value]
            return value

        # Direct dataclass -> reconstruct from dict
        if is_dataclass(hint) and isinstance(hint, type) and isinstance(value, dict):
            try:
                inner_hints = get_type_hints(hint)
                inner_fields = fields(hint)
                kwargs = {}
                for f in inner_fields:
                    fval = value.get(f.name)
                    fhint = inner_hints.get(f.name)
                    if fhint is not None:
                        kwargs[f.name] = self._reconstruct(fval, fhint)
                    else:
                        kwargs[f.name] = fval
                return hint(**kwargs)
            except Exception:
                return value

        return value

    def _dict_to_entity(self, data: Dict[str, Any]) -> T:
        """Convert dict to entity instance, reconstructing nested dataclasses.

        When a field is missing from the stored JSON (schema migration / old records),
        uses field.default or field.default_factory if defined; otherwise the key
        is omitted and the constructor may raise for required fields.
        """
        hints = self._get_hints()
        entity_fields = fields(self._entity_class)

        kwargs = {}
        for f in entity_fields:
            if f.name in data:
                val = data.get(f.name)
                hint = hints.get(f.name)
                if hint is not None:
                    kwargs[f.name] = self._reconstruct(val, hint)
                else:
                    kwargs[f.name] = val
            else:
                # Missing field (e.g. after schema migration): use default if available
                if f.default is not MISSING:
                    kwargs[f.name] = f.default
                elif f.default_factory is not MISSING:
                    kwargs[f.name] = f.default_factory()
                # else: omit so entity_class(**kwargs) may raise for required field

        return self._entity_class(**kwargs)

    def _entity_to_dict(self, entity: T) -> Dict[str, Any]:
        return asdict(entity)

    # ------------------------------------------------------------------
    # CRUD operations
    # ------------------------------------------------------------------

    def get(self, id: str, *, include_deleted: bool = False) -> Result:
        try:
            records = self._read_all_raw()
            records = self._filter_deleted(records, include_deleted)
            for record in records:
                if str(record.get("id")) == str(id):
                    return Result.ok(self._dict_to_entity(record))
            return Result.ok(None)
        except Exception as e:
            return Result.err(f"Error reading {self._file_path}: {e}")

    def save(self, entity: T) -> Result:
        try:
            records = self._read_all_raw()
            entity_dict = self._entity_to_dict(entity)
            entity_id = str(entity_dict.get("id", ""))
            updated = False
            for i, record in enumerate(records):
                if str(record.get("id")) == entity_id:
                    records[i] = entity_dict
                    updated = True
                    break
            if not updated:
                records.append(entity_dict)
            self._write_all_raw(records)
            return Result.ok(entity)
        except Exception as e:
            return Result.err(f"Error saving to {self._file_path}: {e}")

    def delete(self, id: str) -> Result:
        try:
            records = self._read_all_raw()
            original_len = len(records)
            records = [r for r in records if str(r.get("id")) != str(id)]
            if len(records) == original_len:
                return Result.err(f"Entity with id '{id}' not found")
            self._write_all_raw(records)
            return Result.ok(True)
        except Exception as e:
            return Result.err(f"Error deleting from {self._file_path}: {e}")

    def _filter_deleted(
        self,
        records: List[Dict[str, Any]],
        include_deleted: bool,
    ) -> List[Dict[str, Any]]:
        """Exclude soft-deleted records unless include_deleted=True."""
        if include_deleted:
            return records
        return [r for r in records if not r.get("_deleted_at")]

    def _sort_records(
        self,
        records: List[Dict[str, Any]],
        sort_by: Optional[str],
        sort_order: str,
    ) -> List[Dict[str, Any]]:
        """Sort records by sort_by field; sort_order 'asc' or 'desc'."""
        if not sort_by:
            return records
        reverse = (sort_order or "asc").lower() == "desc"
        return sorted(records, key=lambda r: r.get(sort_by, ""), reverse=reverse)

    def find_by(
        self,
        *,
        sort_by: Optional[str] = None,
        sort_order: str = "asc",
        include_deleted: bool = False,
        **criteria,
    ) -> Result:
        try:
            records = self._read_all_raw()
            records = self._filter_deleted(records, include_deleted)

            # Use index for single indexed criterion when possible
            if len(criteria) == 1:
                field, value = next(iter(criteria.items()))
                if field in self._indexed_fields:
                    idx = self._build_indices(records)
                    key = value if not isinstance(value, dict) else json.dumps(value, sort_keys=True, default=str)
                    indices = idx.get(field, {}).get(key, [])
                    matched = [records[i] for i in indices]
                else:
                    matched = [r for r in records if str(r.get(field)) == str(value)]
            else:
                matched = [
                    r for r in records
                    if all(str(r.get(k)) == str(v) for k, v in criteria.items())
                ]
            matched = self._sort_records(matched, sort_by, sort_order)
            return Result.ok([self._dict_to_entity(r) for r in matched])
        except Exception as e:
            return Result.err(f"Error searching {self._file_path}: {e}")

    def find_paginated(
        self,
        page: int = 1,
        page_size: int = 20,
        *,
        sort_by: Optional[str] = None,
        sort_order: str = "asc",
        include_deleted: bool = False,
        **criteria,
    ) -> Result:
        try:
            records = self._read_all_raw()
            records = self._filter_deleted(records, include_deleted)
            if criteria:
                records = [
                    r for r in records
                    if all(str(r.get(k)) == str(v) for k, v in criteria.items())
                ]
            records = self._sort_records(records, sort_by, sort_order)
            total_items = len(records)
            total_pages = max(1, math.ceil(total_items / page_size))
            start = (page - 1) * page_size
            items = [self._dict_to_entity(r) for r in records[start:start + page_size]]
            return Result.ok(Page(
                items=items, page=page, page_size=page_size,
                total_items=total_items, total_pages=total_pages,
            ))
        except Exception as e:
            return Result.err(f"Error paginating {self._file_path}: {e}")

    def count(self, *, include_deleted: bool = False, **criteria) -> Result:
        try:
            records = self._read_all_raw()
            records = self._filter_deleted(records, include_deleted)
            if criteria:
                records = [
                    r for r in records
                    if all(str(r.get(k)) == str(v) for k, v in criteria.items())
                ]
            return Result.ok(len(records))
        except Exception as e:
            return Result.err(f"Error counting {self._file_path}: {e}")

    def get_all(self, *, include_deleted: bool = False) -> Result:
        try:
            records = self._read_all_raw()
            records = self._filter_deleted(records, include_deleted)
            return Result.ok([self._dict_to_entity(r) for r in records])
        except Exception as e:
            return Result.err(f"Error reading all from {self._file_path}: {e}")

    def soft_delete(self, id: str) -> Result:
        """Mark record as deleted (set _deleted_at). Excluded from queries unless include_deleted=True."""
        try:
            records = self._read_all_raw()
            for r in records:
                if str(r.get("id")) == str(id):
                    r["_deleted_at"] = datetime.now(timezone.utc).isoformat()
                    self._write_all_raw(records)
                    return Result.ok(True)
            return Result.err(f"Entity with id '{id}' not found")
        except Exception as e:
            return Result.err(f"Error soft-deleting from {self._file_path}: {e}")

    def restore(self, id: str) -> Result:
        """Clear _deleted_at so the entity appears in queries again."""
        try:
            records = self._read_all_raw()
            for r in records:
                if str(r.get("id")) == str(id):
                    r.pop("_deleted_at", None)
                    self._write_all_raw(records)
                    return Result.ok(True)
            return Result.err(f"Entity with id '{id}' not found")
        except Exception as e:
            return Result.err(f"Error restoring in {self._file_path}: {e}")

    def find_where(
        self,
        spec: Spec,
        *,
        sort_by: Optional[str] = None,
        sort_order: str = "asc",
        include_deleted: bool = False,
    ) -> Result:
        """Find entities matching the specification. include_deleted=True includes soft-deleted."""
        try:
            records = self._read_all_raw()
            records = self._filter_deleted(records, include_deleted)
            matched = [r for r in records if spec.matches(r)]
            matched = self._sort_records(matched, sort_by, sort_order)
            return Result.ok([self._dict_to_entity(r) for r in matched])
        except Exception as e:
            return Result.err(f"Error in find_where: {e}")

    def count_where(self, spec: Spec, *, include_deleted: bool = False) -> Result:
        """Count entities matching the specification. include_deleted=True includes soft-deleted."""
        try:
            records = self._read_all_raw()
            records = self._filter_deleted(records, include_deleted)
            count = sum(1 for r in records if spec.matches(r))
            return Result.ok(count)
        except Exception as e:
            return Result.err(f"Error in count_where: {e}")

    def clear(self) -> Result:
        try:
            self._write_all_raw([])
            return Result.ok(True)
        except Exception as e:
            return Result.err(f"Error clearing {self._file_path}: {e}")

    # ------------------------------------------------------------------
    # Bulk operations (Gap 4)
    # ------------------------------------------------------------------

    def save_many(self, entities: list) -> Result:
        """Save multiple entities in a single read/write cycle. Returns Result[int, str]."""
        try:
            records = self._read_all_raw()
            existing_ids = {str(r.get("id")): i for i, r in enumerate(records)}
            count = 0
            for entity in entities:
                entity_dict = self._entity_to_dict(entity)
                eid = str(entity_dict.get("id", ""))
                if eid in existing_ids:
                    records[existing_ids[eid]] = entity_dict
                else:
                    records.append(entity_dict)
                    existing_ids[eid] = len(records) - 1
                count += 1
            self._write_all_raw(records)
            return Result.ok(count)
        except Exception as e:
            return Result.err(f"Error in save_many: {e}")

    def delete_where(self, **criteria) -> Result:
        """Delete all entities matching criteria. Returns Result[int, str] (count deleted)."""
        try:
            records = self._read_all_raw()
            keep = []
            deleted = 0
            for r in records:
                if all(str(r.get(k)) == str(v) for k, v in criteria.items()):
                    deleted += 1
                else:
                    keep.append(r)
            self._write_all_raw(keep)
            return Result.ok(deleted)
        except Exception as e:
            return Result.err(f"Error in delete_where: {e}")

    def update_where(self, criteria: dict, updates: dict) -> Result:
        """Update fields on all entities matching criteria. Returns Result[int, str] (count updated)."""
        try:
            records = self._read_all_raw()
            updated_count = 0
            for r in records:
                if all(str(r.get(k)) == str(v) for k, v in criteria.items()):
                    r.update(updates)
                    updated_count += 1
            self._write_all_raw(records)
            return Result.ok(updated_count)
        except Exception as e:
            return Result.err(f"Error in update_where: {e}")
