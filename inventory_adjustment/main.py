#!/usr/bin/env python3
"""Inventory Adjustment System - Interactive Console Runner.

Run this to test the inventory adjustment business logic through the console.
All data is stored in data/ as TXT files (JSON lines).

Usage:
    cd inventory_adjustment
    python main.py
"""

import sys
from pathlib import Path

_project_root = str(Path(__file__).parent)
sys.path.insert(0, str(Path(__file__).parent.parent))
sys.path.insert(0, _project_root)

from rage_business_core.mocks.console_runner import ConsoleRunner
from rage_business_core.mocks.console_presenter import ConsolePresenter
from kernel.container import get_container
from application.commands.adjust_inventory_command import AdjustInventoryCommand
from application.commands.process_deltas_command import ProcessDeltasCommand


def main():
    container = get_container()
    runner = ConsoleRunner("Inventory Adjustment System")
    presenter = runner.presenter

    def view_inventory():
        """View all inventory items."""
        api = container.get_inventory_api()
        result = api.get_all_items()
        if result.is_ok():
            items = result.unwrap()
            if not items:
                presenter.info("No inventory items found.")
                return
            rows = [[i.id, str(i.current_quantity)] for i in items]
            presenter.table(["Item ID", "Quantity"], rows)
        else:
            presenter.error("Failed to load inventory", result.unwrap_err())

    def adjust_inventory():
        """Adjust an inventory item's quantity."""
        item_id = ConsoleRunner.prompt("Item ID")
        if not item_id:
            presenter.warning("Item ID is required.")
            return

        # Get current item
        api = container.get_inventory_api()
        item_result = api.get_item(item_id)
        if item_result.is_err():
            presenter.error("Item not found", item_result.unwrap_err())
            return

        item = item_result.unwrap()
        presenter.info(f"Current quantity for '{item_id}': {item.current_quantity}")

        new_qty = ConsoleRunner.prompt_int("New quantity")

        command = AdjustInventoryCommand(
            item_id=item_id,
            current_quantity=item.current_quantity,
            new_quantity=new_qty,
        )

        use_case = container.get_adjust_inventory_use_case()
        result = use_case.execute(command)

        if result.is_ok():
            presenter.success("Adjustment processed!")
        else:
            presenter.error("Adjustment failed", result.unwrap_err())

    def view_pending_deltas():
        """View pending deltas (saved during blackout)."""
        repo = container.get_delta_repository()
        result = repo.get_all_pending()
        if result.is_err():
            presenter.error("Failed to load deltas", result.unwrap_err())
            return
        deltas = result.unwrap()
        if not deltas:
            presenter.info("No pending deltas.")
            return
        rows = [[d.id, d.item_id, str(d.delta), str(d.created_at)] for d in deltas]
        presenter.table(["Delta ID", "Item ID", "Delta", "Created At"], rows)

    def process_deltas():
        """Process all pending deltas (simulates cron job)."""
        use_case = container.get_process_deltas_use_case()
        command = ProcessDeltasCommand()
        result = use_case.execute(command)

        if result.is_ok():
            counts = result.unwrap()
            presenter.success(
                "Deltas processed",
                {"processed": counts["processed"], "failed": counts["failed"]},
            )
        else:
            presenter.error("Failed to process deltas", result.unwrap_err())

    def check_blackout():
        """Check if currently in blackout period."""
        use_case = container.get_verify_blackout_use_case()
        result = use_case.execute()
        if result.is_ok():
            in_blackout = result.unwrap()
            if in_blackout:
                presenter.warning("Currently IN blackout period. Adjustments will save deltas.")
            else:
                presenter.success("NOT in blackout period. Adjustments will apply directly.")
        else:
            presenter.error("Failed to check blackout", result.unwrap_err())

    def view_blackout_config():
        """View blackout period configuration."""
        config = container.get_blackout_config()
        result = config.get_blackout_period()
        if result.is_ok():
            period = result.unwrap()
            presenter.info(f"Blackout: {period.start_time} to {period.end_time}")
        else:
            presenter.error("Failed to get config", result.unwrap_err())

    # Register actions
    runner.register_action("View inventory", view_inventory)
    runner.register_action("Adjust inventory", adjust_inventory)
    runner.register_action("View pending deltas", view_pending_deltas)
    runner.register_action("Process pending deltas (cron)", process_deltas)
    runner.register_action("Check blackout status", check_blackout)
    runner.register_action("View blackout config", view_blackout_config)

    runner.run()


if __name__ == "__main__":
    main()
