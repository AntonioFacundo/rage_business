#!/usr/bin/env python3
"""TestVerify - Interactive Console Runner.

Run this to test business logic through the console.
Replace with FastAPI, Flask, etc. when ready for production.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
sys.path.insert(0, str(Path(__file__).parent))

from rage_business_core.mocks.console_runner import ConsoleRunner
from kernel.container import get_container
import importlib.util as _ilu
def _load_mod(n, p):
    s = _ilu.spec_from_file_location(n, p); m = _ilu.module_from_spec(s); s.loader.exec_module(m); return m
_order_console_mod = _load_mod('order_console', str(Path(__file__).parent / 'platform' / 'incoming' / 'order_console.py'))
register_order_actions = _order_console_mod.register_order_actions


def main():
    container = get_container()
    runner = ConsoleRunner("TestVerify")

    # Register actions here. Example:
    # runner.register_action("Create product", lambda: create_product_flow(container))
    # runner.register_action("List products", lambda: list_products_flow(container))

    runner.register_action(
        "About",
        lambda: runner.presenter.info("TestVerify - Built with Rage Business Framework"),
    )

    register_order_actions(runner, container)

    runner.run()


if __name__ == "__main__":
    main()
