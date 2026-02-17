"""Simple test runner."""

import sys
from pathlib import Path

# Add paths
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent))

print("Testing imports...")
try:
    from tests.unit.test_verificar_blackout_period import test_verificar_blackout_fuera_del_periodo
    print("Import successful!")
    print("Running test...")
    test_verificar_blackout_fuera_del_periodo()
    print("Test PASSED!")
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
