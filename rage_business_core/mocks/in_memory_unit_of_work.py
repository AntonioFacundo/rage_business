"""In-memory Unit of Work: snapshot/rollback for TxtFileRepository.

Provides transactional behavior for operations spanning multiple repositories.
On begin(), snapshots all repository files. On rollback(), restores them.
On commit(), the changes already written by repos are kept.

Replace with: SQLAlchemy Session, Django transaction.atomic, etc.
"""

import os
import shutil
from typing import List
from rage_business_core.core_types.result import Result


class InMemoryUnitOfWork:
    """Unit of Work that snapshots TXT files for rollback.

    Usage:
        order_repo = TxtFileRepository("data/orders.txt", Order)
        product_repo = TxtFileRepository("data/products.txt", Product)

        uow = InMemoryUnitOfWork(order_repo, product_repo)

        with uow:
            order_repo.save(order)
            product_repo.save(updated_product)
            # if exception -> auto rollback to snapshot
        # if no exception -> commit (keep changes)

    Or manually:
        uow.begin()
        try:
            order_repo.save(order)
            product_repo.save(updated_product)
            uow.commit()
        except Exception:
            uow.rollback()
    """

    def __init__(self, *repos) -> None:
        """Initialize with repositories to manage.

        Args:
            *repos: TxtFileRepository instances. Each must have a _file_path attribute.
        """
        self._repos = repos
        self._snapshots: dict = {}
        self._active = False

    def begin(self) -> Result:
        """Start transaction: snapshot all repository files."""
        try:
            self._snapshots.clear()
            for repo in self._repos:
                file_path = repo._file_path
                if os.path.exists(file_path):
                    with open(file_path, "r", encoding="utf-8") as f:
                        self._snapshots[file_path] = f.read()
                else:
                    self._snapshots[file_path] = ""
            self._active = True
            return Result.ok(None)
        except Exception as e:
            return Result.err(f"Failed to begin transaction: {e}")

    def commit(self) -> Result:
        """Commit transaction: discard snapshots, keep current state."""
        try:
            self._snapshots.clear()
            self._active = False
            return Result.ok(None)
        except Exception as e:
            return Result.err(f"Failed to commit: {e}")

    def rollback(self) -> Result:
        """Rollback transaction: restore all files to snapshot state."""
        try:
            for file_path, content in self._snapshots.items():
                dir_path = os.path.dirname(file_path)
                if dir_path:
                    os.makedirs(dir_path, exist_ok=True)
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(content)
            self._snapshots.clear()
            self._active = False
            return Result.ok(None)
        except Exception as e:
            return Result.err(f"Failed to rollback: {e}")

    @property
    def is_active(self) -> bool:
        """Check if a transaction is active."""
        return self._active

    def __enter__(self):
        """Context manager: begin on enter."""
        self.begin()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager: commit if OK, rollback if exception."""
        if exc_type is not None:
            self.rollback()
        else:
            self.commit()
        return False  # don't suppress exceptions
