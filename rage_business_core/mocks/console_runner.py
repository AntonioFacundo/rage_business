"""Console runner: interactive menu-driven CLI for testing business logic.

Default incoming adapter. Provides a menu to execute use cases from console.
Replace with: FastAPI routes, Flask views, gRPC handlers, CLI commands, etc.
"""

from typing import Callable, Any, List, Tuple, Optional
from rage_business_core.mocks.console_presenter import ConsolePresenter


class ConsoleRunner:
    """Interactive console menu that executes use cases.

    Usage:
        runner = ConsoleRunner("Inventory System")

        runner.register_action(
            label="Create product",
            handler=lambda: create_product_flow(container),
        )
        runner.register_action(
            label="List products",
            handler=lambda: list_products_flow(container),
        )

        runner.run()

    Output:
        ==================================================
          Inventory System
        ==================================================
          1. Create product
          2. List products
          0. Exit
        --------------------------------------------------
        > 1
        Name: Widget
        Quantity: 10
        [OK] Product created!
    """

    def __init__(self, title: str = "Application") -> None:
        self._title = title
        self._actions: List[Tuple[str, Callable[[], None]]] = []
        self._presenter = ConsolePresenter(title)
        self._before_menu: Optional[Callable[[], None]] = None

    @property
    def presenter(self) -> ConsolePresenter:
        """Access the console presenter for formatted output."""
        return self._presenter

    def register_action(self, label: str, handler: Callable[[], None]) -> "ConsoleRunner":
        """Register a menu action. Returns self for chaining.

        Args:
            label: Display text in the menu (e.g. "Create product").
            handler: Function to call when selected.
        """
        self._actions.append((label, handler))
        return self

    def set_before_menu(self, callback: Callable[[], None]) -> "ConsoleRunner":
        """Set a callback to run before showing the menu each iteration.

        Useful for showing current state, counters, etc.
        """
        self._before_menu = callback
        return self

    def _show_menu(self) -> None:
        """Display the interactive menu."""
        self._presenter.header()
        if self._before_menu:
            self._before_menu()
        print()
        for i, (label, _) in enumerate(self._actions, 1):
            print(f"  {i}. {label}")
        print(f"  0. Exit")
        print(f"  {'-' * 46}")

    def _get_input(self, prompt: str = "> ") -> str:
        """Get user input with error handling."""
        try:
            return input(prompt).strip()
        except (EOFError, KeyboardInterrupt):
            return "0"

    def run(self) -> None:
        """Start the interactive menu loop."""
        while True:
            self._show_menu()
            choice = self._get_input("> ")

            if choice == "0":
                print("\n  Goodbye!\n")
                break

            try:
                index = int(choice) - 1
                if 0 <= index < len(self._actions):
                    label, handler = self._actions[index]
                    print(f"\n  --- {label} ---")
                    try:
                        handler()
                    except Exception as e:
                        self._presenter.error(f"Unexpected error in '{label}'", str(e))
                else:
                    self._presenter.warning(f"Invalid option: {choice}")
            except ValueError:
                self._presenter.warning(f"Please enter a number (0-{len(self._actions)})")

    @staticmethod
    def prompt(label: str, default: str = "") -> str:
        """Prompt user for input with optional default.

        Args:
            label: Prompt text (e.g. "Name").
            default: Default value shown in brackets.

        Returns:
            User input or default if empty.
        """
        if default:
            value = input(f"  {label} [{default}]: ").strip()
            return value if value else default
        else:
            return input(f"  {label}: ").strip()

    @staticmethod
    def prompt_int(label: str, default: Optional[int] = None) -> int:
        """Prompt user for integer input."""
        while True:
            if default is not None:
                raw = input(f"  {label} [{default}]: ").strip()
                if not raw:
                    return default
            else:
                raw = input(f"  {label}: ").strip()
            try:
                return int(raw)
            except ValueError:
                print(f"  Please enter a valid number.")

    @staticmethod
    def prompt_confirm(label: str, default: bool = False) -> bool:
        """Prompt user for yes/no confirmation."""
        suffix = "[Y/n]" if default else "[y/N]"
        raw = input(f"  {label} {suffix}: ").strip().lower()
        if not raw:
            return default
        return raw in ("y", "yes", "si", "s")

    @staticmethod
    def prompt_choice(label: str, options: List[str]) -> str:
        """Prompt user to choose from a list of options."""
        print(f"  {label}:")
        for i, opt in enumerate(options, 1):
            print(f"    {i}. {opt}")
        while True:
            raw = input(f"  Choose (1-{len(options)}): ").strip()
            try:
                idx = int(raw) - 1
                if 0 <= idx < len(options):
                    return options[idx]
            except ValueError:
                pass
            print(f"  Please enter a number between 1 and {len(options)}.")

    def prompt_paginated_table(
        self,
        headers: List[str],
        fetch_page_fn,
        row_mapper,
        page_size: int = 10,
    ) -> None:
        """Display a paginated table with Next/Prev/Quit navigation.

        Args:
            headers: Column headers (e.g. ["ID", "Name", "Price"]).
            fetch_page_fn: Callable(page, page_size) -> Result[Page, str].
            row_mapper: Callable(entity) -> List[str] to convert entity to row cells.
            page_size: Items per page (default 10).

        Usage:
            runner.prompt_paginated_table(
                headers=["ID", "Name"],
                fetch_page_fn=lambda p, s: repo.find_paginated(page=p, page_size=s),
                row_mapper=lambda e: [e.id, e.name],
                page_size=10,
            )
        """
        current_page = 1
        while True:
            result = fetch_page_fn(current_page, page_size)
            if result.is_err():
                self._presenter.error("Failed to load page", result.unwrap_err())
                break

            page = result.unwrap()
            items = page.items if hasattr(page, "items") else page
            total_pages = page.total_pages if hasattr(page, "total_pages") else 1
            total_items = page.total_items if hasattr(page, "total_items") else len(items)

            if not items and current_page == 1:
                self._presenter.info("No records found.")
                break

            rows = [row_mapper(item) for item in items]
            self._presenter.table(headers, rows)
            print(f"  Page {current_page}/{total_pages} ({total_items} total)")

            # Navigation
            nav_options = []
            if current_page < total_pages:
                nav_options.append("[N]ext")
            if current_page > 1:
                nav_options.append("[P]rev")
            nav_options.append("[Q]uit")

            try:
                choice = input(f"  {' / '.join(nav_options)}: ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                break

            if choice in ("n", "next") and current_page < total_pages:
                current_page += 1
            elif choice in ("p", "prev") and current_page > 1:
                current_page -= 1
            elif choice in ("q", "quit", ""):
                break
