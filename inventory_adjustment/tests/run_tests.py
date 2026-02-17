"""Script to run all tests."""

import sys
from pathlib import Path

# Add parent directories to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))  # rage framework root
sys.path.insert(0, str(Path(__file__).parent.parent))  # inventory_adjustment root

# Import tests
from tests.unit.test_adjust_inventory import (
    test_adjust_inventory_outside_blackout,
    test_adjust_inventory_during_blackout,
    test_adjust_inventory_api_error,
    test_adjust_inventory_save_delta_error,
)
from tests.unit.test_process_pending_deltas import (
    test_process_pending_deltas_success,
    test_process_pending_deltas_with_errors,
    test_process_pending_deltas_during_blackout,
    test_process_pending_deltas_one_by_one,
)
from tests.unit.test_verify_blackout_period import (
    test_verify_blackout_outside_period,
    test_verify_blackout_during_period,
    test_verify_blackout_spans_midnight,
    test_verify_blackout_normal_period,
)


def run_test(test_func, test_name):
    """Run a test and report result."""
    try:
        test_func()
        print(f"[PASS] {test_name}")
        return True
    except AssertionError as e:
        print(f"[FAIL] {test_name}: {e}")
        return False
    except Exception as e:
        print(f"[ERROR] {test_name}: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("=" * 70)
    print("Running Inventory Adjustment System Tests")
    print("=" * 70)
    print()

    tests = [
        # AdjustInventory tests
        (test_adjust_inventory_outside_blackout, "test_adjust_inventory_outside_blackout"),
        (test_adjust_inventory_during_blackout, "test_adjust_inventory_during_blackout"),
        (test_adjust_inventory_api_error, "test_adjust_inventory_api_error"),
        (test_adjust_inventory_save_delta_error, "test_adjust_inventory_save_delta_error"),
        # ProcessPendingDeltas tests
        (test_process_pending_deltas_success, "test_process_pending_deltas_success"),
        (test_process_pending_deltas_with_errors, "test_process_pending_deltas_with_errors"),
        (test_process_pending_deltas_during_blackout, "test_process_pending_deltas_during_blackout"),
        (test_process_pending_deltas_one_by_one, "test_process_pending_deltas_one_by_one"),
        # VerifyBlackout tests
        (test_verify_blackout_outside_period, "test_verify_blackout_outside_period"),
        (test_verify_blackout_during_period, "test_verify_blackout_during_period"),
        (test_verify_blackout_spans_midnight, "test_verify_blackout_spans_midnight"),
        (test_verify_blackout_normal_period, "test_verify_blackout_normal_period"),
    ]

    passed = 0
    failed = 0

    for test_func, test_name in tests:
        if run_test(test_func, test_name):
            passed += 1
        else:
            failed += 1

    print()
    print("=" * 70)
    print(f"Results: {passed} passed, {failed} failed, {len(tests)} total")
    print("=" * 70)

    if failed > 0:
        sys.exit(1)
    else:
        print("[SUCCESS] All tests passed!")


if __name__ == "__main__":
    main()
