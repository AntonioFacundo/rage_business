"""Script simple para verificar que todos los imports funcionan."""

import sys
from pathlib import Path

# Agregar el directorio padre al path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Test imports
print("Testing imports...")

try:
    from rage_business_core import (
        CORE_VERSION,
        Result,
        Option,
        EventBase,
        is_valid_id,
        require_valid_id,
        EventBus,
        DeterministicRng,
        LoggerPort,
        ClockPort,
        RngPort,
        ProfilingPort,
        FileStorePort,
        CachePort,
        RepositoryPort,
        UnitOfWorkPort,
        EventPublisherPort,
        IdGeneratorPort,
    )
    print("[OK] All imports successful")
    print(f"[OK] Core version: {CORE_VERSION}")
except ImportError as e:
    print(f"[ERROR] Import error: {e}")
    sys.exit(1)

# Test básico de Result
print("\nTesting Result...")
r = Result.ok(42)
assert r.is_ok()
assert r.unwrap() == 42
print("[OK] Result.ok works")

r = Result.err("error")
assert r.is_err()
assert r.unwrap_err() == "error"
print("[OK] Result.err works")

# Test básico de RNG
print("\nTesting RNG...")
rng = DeterministicRng()
rng.seed(12345)
val1 = rng.randint(1, 100)
rng.seed(12345)
val2 = rng.randint(1, 100)
assert val1 == val2
print("[OK] RNG is deterministic")

# Test básico de EventBus
print("\nTesting EventBus...")
bus = EventBus()
received = []

class TestEvent(EventBase):
    def __init__(self, value: str):
        super().__init__()
        self.value = value

bus.subscribe(TestEvent, lambda e: received.append(e.value))
bus.emit(TestEvent("test"))
assert received == ["test"]
print("[OK] EventBus works")

print("\n[SUCCESS] All tests passed!")
