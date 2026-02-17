"""Local file store: stores files on disk in data/files/.

Default file storage mock for development.
Replace with: S3, GCS, Azure Blob, MinIO, etc.
"""

import os
import fnmatch
from typing import List, Optional
from rage_business_core.core_types.result import Result


class LocalFileStore:
    """Local filesystem implementation of FileStorePort.

    Stores all files under a base directory (default: data/files/).

    Usage:
        store = LocalFileStore("data/files")
        store.write_text("reports/sales.csv", "id,amount\\n1,100")
        content = store.read_text("reports/sales.csv").unwrap()

        store.write_bytes("images/logo.png", png_bytes)
        data = store.read_bytes("images/logo.png").unwrap()

        files = store.list_files("reports", "*.csv").unwrap()
        store.delete("reports/sales.csv")
    """

    def __init__(self, base_dir: str = "data/files") -> None:
        self._base_dir = base_dir
        os.makedirs(base_dir, exist_ok=True)

    def _full_path(self, path: str) -> str:
        return os.path.join(self._base_dir, path)

    def exists(self, path: str) -> bool:
        return os.path.exists(self._full_path(path))

    def read_text(self, path: str) -> Result:
        try:
            full = self._full_path(path)
            if not os.path.exists(full):
                return Result.err(f"File not found: {path}")
            with open(full, "r", encoding="utf-8") as f:
                return Result.ok(f.read())
        except Exception as e:
            return Result.err(f"Error reading {path}: {e}")

    def write_text(self, path: str, content: str) -> Result:
        try:
            full = self._full_path(path)
            os.makedirs(os.path.dirname(full), exist_ok=True) if os.path.dirname(full) else None
            with open(full, "w", encoding="utf-8") as f:
                f.write(content)
            return Result.ok(True)
        except Exception as e:
            return Result.err(f"Error writing {path}: {e}")

    def read_bytes(self, path: str) -> Result:
        try:
            full = self._full_path(path)
            if not os.path.exists(full):
                return Result.err(f"File not found: {path}")
            with open(full, "rb") as f:
                return Result.ok(f.read())
        except Exception as e:
            return Result.err(f"Error reading bytes {path}: {e}")

    def write_bytes(self, path: str, data: bytes) -> Result:
        try:
            full = self._full_path(path)
            dir_path = os.path.dirname(full)
            if dir_path:
                os.makedirs(dir_path, exist_ok=True)
            with open(full, "wb") as f:
                f.write(data)
            return Result.ok(True)
        except Exception as e:
            return Result.err(f"Error writing bytes {path}: {e}")

    def delete(self, path: str) -> Result:
        try:
            full = self._full_path(path)
            if not os.path.exists(full):
                return Result.err(f"File not found: {path}")
            os.remove(full)
            return Result.ok(True)
        except Exception as e:
            return Result.err(f"Error deleting {path}: {e}")

    def list_files(self, directory: str = "", pattern: Optional[str] = None) -> Result:
        try:
            full_dir = self._full_path(directory) if directory else self._base_dir
            if not os.path.isdir(full_dir):
                return Result.ok([])
            all_files = []
            for root, _, files in os.walk(full_dir):
                for fname in files:
                    rel = os.path.relpath(os.path.join(root, fname), self._base_dir)
                    rel = rel.replace("\\", "/")
                    if pattern is None or fnmatch.fnmatch(fname, pattern):
                        all_files.append(rel)
            return Result.ok(sorted(all_files))
        except Exception as e:
            return Result.err(f"Error listing files: {e}")
