#!/usr/bin/env python3
"""Inventory Adjustment System - Example Usage Script.

Non-interactive script that demonstrates all use cases.
Data is stored in data/ as TXT files.

Usage:
    cd inventory_adjustment
    python example_usage.py
"""

import sys
from pathlib import Path

_project_root = str(Path(__file__).parent)
sys.path.insert(0, str(Path(__file__).parent.parent))
sys.path.insert(0, _project_root)

from infrastructure.outgoing.clock_adapter import FixedClockAdapter
from kernel.container import Container
from application.commands.adjust_inventory_command import AdjustInventoryCommand
from application.commands.process_deltas_command import ProcessDeltasCommand
from datetime import datetime


def example_adjust_outside_blackout():
    """Example: Adjust inventory outside blackout period."""
    print("\n=== Example: Adjust outside blackout ===")

    # Create container (2 PM - NOT in blackout)
    fixed_clock = FixedClockAdapter(datetime(2026, 2, 15, 14, 0, 0))
    container = Container(clock=fixed_clock)

    # View current inventory
    items = container.get_inventory_api().get_all_items().unwrap()
    print(f"  Inventory before: {[(i.id, i.current_quantity) for i in items]}")

    # Adjust inventory (not in blackout -> updates directly)
    command = AdjustInventoryCommand(
        item_id="item_001",
        current_quantity=50,
        new_quantity=60,
    )
    use_case = container.get_adjust_inventory_use_case()
    result = use_case.execute(command)

    if result.is_ok():
        print("  Result: Adjustment applied directly!")
        item = container.get_inventory_api().get_item("item_001").unwrap()
        print(f"  New quantity: {item.current_quantity}")
    else:
        print(f"  Result: Failed - {result.unwrap_err()}")


def example_adjust_during_blackout():
    """Example: Adjust inventory during blackout (saves delta)."""
    print("\n=== Example: Adjust during blackout ===")

    # Create container (11 PM - IN blackout)
    fixed_clock = FixedClockAdapter(datetime(2026, 2, 15, 23, 0, 0))
    container = Container(clock=fixed_clock)

    command = AdjustInventoryCommand(
        item_id="item_002",
        current_quantity=100,
        new_quantity=115,
    )
    use_case = container.get_adjust_inventory_use_case()
    result = use_case.execute(command)

    if result.is_ok():
        deltas_result = container.get_delta_repository().get_all_pending()
        deltas = deltas_result.unwrap() if deltas_result.is_ok() else []
        print(f"  Result: Delta saved! ({len(deltas)} pending delta(s))")
        for d in deltas:
            print(f"    - Item {d.item_id}: delta={d.delta}")
    else:
        print(f"  Result: Failed - {result.unwrap_err()}")


def example_process_deltas():
    """Example: Process pending deltas when blackout ends."""
    print("\n=== Example: Process pending deltas ===")

    # First create some deltas (during blackout at 11 PM)
    blackout_clock = FixedClockAdapter(datetime(2026, 2, 15, 23, 0, 0))
    blackout_container = Container(clock=blackout_clock)

    adjust_uc = blackout_container.get_adjust_inventory_use_case()
    adjust_uc.execute(AdjustInventoryCommand("item_001", 50, 55))
    adjust_uc.execute(AdjustInventoryCommand("item_003", 25, 30))

    deltas_result = blackout_container.get_delta_repository().get_all_pending()
    deltas = deltas_result.unwrap() if deltas_result.is_ok() else []
    print(f"  Pending deltas before processing: {len(deltas)}")

    # Now process (7 AM - blackout ended)
    morning_clock = FixedClockAdapter(datetime(2026, 2, 16, 7, 0, 0))
    morning_container = Container(clock=morning_clock)

    process_uc = morning_container.get_process_deltas_use_case()
    result = process_uc.execute(ProcessDeltasCommand())

    if result.is_ok():
        counts = result.unwrap()
        print(f"  Result: Processed={counts['processed']}, Failed={counts['failed']}")
    else:
        print(f"  Result: Failed - {result.unwrap_err()}")


if __name__ == "__main__":
    print("=" * 50)
    print("  Inventory Adjustment System - Examples")
    print("=" * 50)
    print("\n  Data stored in: data/*.txt (JSON lines)")
    print("  Blackout: 10 PM - 6 AM")

    example_adjust_outside_blackout()
    example_adjust_during_blackout()
    example_process_deltas()

    print("\n" + "=" * 50)
    print("  Examples completed!")
    print("  Run 'python main.py' for interactive console.")
    print("=" * 50)
