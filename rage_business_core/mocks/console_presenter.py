"""Console presenter: formatted console output for use cases.

Default presentation layer. Prints results in a readable format.
Replace with: FastAPI responses, HTML templates, gRPC, etc.
"""

from typing import Any, List, Optional
from rage_business_core.core_types.result import Result


class ConsolePresenter:
    """Formatted console output for business operations.

    Usage:
        presenter = ConsolePresenter("Inventory System")
        presenter.success("Item created", {"id": "1", "name": "Widget"})
        presenter.error("Failed to create item", "Name cannot be empty")
        presenter.table(["ID", "Name", "Qty"], [["1", "Widget", "10"], ["2", "Gadget", "5"]])
    """

    def __init__(self, title: str = "Application") -> None:
        self._title = title

    def header(self, text: Optional[str] = None) -> None:
        """Print a header."""
        title = text or self._title
        print(f"\n{'=' * 50}")
        print(f"  {title}")
        print(f"{'=' * 50}")

    def success(self, message: str, data: Any = None) -> None:
        """Print success message with optional data."""
        print(f"\n  [OK] {message}")
        if data is not None:
            self._print_data(data)

    def error(self, message: str, detail: str = "") -> None:
        """Print error message."""
        print(f"\n  [ERROR] {message}")
        if detail:
            print(f"  Detail: {detail}")

    def info(self, message: str) -> None:
        """Print info message."""
        print(f"\n  [INFO] {message}")

    def warning(self, message: str) -> None:
        """Print warning message."""
        print(f"\n  [WARN] {message}")

    def table(self, headers: List[str], rows: List[List[str]]) -> None:
        """Print a formatted table."""
        if not headers:
            return

        # Calculate column widths
        widths = [len(h) for h in headers]
        for row in rows:
            for i, cell in enumerate(row):
                if i < len(widths):
                    widths[i] = max(widths[i], len(str(cell)))

        # Print header
        header_line = " | ".join(h.ljust(widths[i]) for i, h in enumerate(headers))
        separator = "-+-".join("-" * w for w in widths)
        print(f"\n  {header_line}")
        print(f"  {separator}")

        # Print rows
        if not rows:
            print("  (no data)")
        for row in rows:
            cells = []
            for i, cell in enumerate(row):
                w = widths[i] if i < len(widths) else len(str(cell))
                cells.append(str(cell).ljust(w))
            print(f"  {' | '.join(cells)}")

        print(f"\n  Total: {len(rows)} record(s)")

    def result(self, res: Result, success_msg: str = "Operation successful") -> None:
        """Print a Result (Ok or Err)."""
        if res.is_ok():
            self.success(success_msg, res.unwrap())
        else:
            self.error("Operation failed", res.unwrap_err())

    def separator(self) -> None:
        """Print a visual separator."""
        print(f"  {'-' * 46}")

    def _print_data(self, data: Any) -> None:
        """Print data in a readable format."""
        if isinstance(data, dict):
            for k, v in data.items():
                print(f"    {k}: {v}")
        elif isinstance(data, list):
            for item in data:
                if isinstance(item, dict):
                    for k, v in item.items():
                        print(f"    {k}: {v}")
                    print()
                else:
                    print(f"    - {item}")
        elif hasattr(data, "__dataclass_fields__"):
            from dataclasses import asdict
            for k, v in asdict(data).items():
                print(f"    {k}: {v}")
        else:
            print(f"    {data}")
