"""Script para correr todos los tests sin pytest."""

import sys
from pathlib import Path

# Agregar el directorio padre al path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Importar tests
from tests.test_result import (
    test_result_ok,
    test_result_err,
    test_result_map,
    test_result_map_err,
    test_result_and_then,
)
from tests.test_rng import (
    test_rng_deterministic,
    test_rng_choice,
    test_rng_shuffle,
)
from tests.test_event_bus import (
    test_event_bus_subscribe_emit,
    test_event_bus_priority,
    test_event_bus_cancel,
)


def run_test(test_func, test_name):
    """Ejecutar un test y reportar resultado."""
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
    """Ejecutar todos los tests."""
    print("=" * 60)
    print("Running Rage Business Core Tests")
    print("=" * 60)
    print()
    
    tests = [
        # Result tests
        (test_result_ok, "test_result_ok"),
        (test_result_err, "test_result_err"),
        (test_result_map, "test_result_map"),
        (test_result_map_err, "test_result_map_err"),
        (test_result_and_then, "test_result_and_then"),
        # RNG tests
        (test_rng_deterministic, "test_rng_deterministic"),
        (test_rng_choice, "test_rng_choice"),
        (test_rng_shuffle, "test_rng_shuffle"),
        # EventBus tests
        (test_event_bus_subscribe_emit, "test_event_bus_subscribe_emit"),
        (test_event_bus_priority, "test_event_bus_priority"),
        (test_event_bus_cancel, "test_event_bus_cancel"),
    ]
    
    passed = 0
    failed = 0
    
    for test_func, test_name in tests:
        if run_test(test_func, test_name):
            passed += 1
        else:
            failed += 1
    
    print()
    print("=" * 60)
    print(f"Results: {passed} passed, {failed} failed, {len(tests)} total")
    print("=" * 60)
    
    if failed > 0:
        sys.exit(1)
    else:
        print("[SUCCESS] All tests passed!")


if __name__ == "__main__":
    main()
