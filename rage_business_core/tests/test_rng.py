"""Tests para RNG determinista."""

from rage_business_core.rng import DeterministicRng


def test_rng_deterministic():
    """Test que mismo seed → misma secuencia."""
    rng1 = DeterministicRng()
    rng1.seed(12345)
    
    rng2 = DeterministicRng()
    rng2.seed(12345)
    
    # Misma secuencia
    assert rng1.randint(1, 100) == rng2.randint(1, 100)
    assert rng1.randint(1, 100) == rng2.randint(1, 100)
    assert rng1.random() == rng2.random()


def test_rng_choice():
    """Test RNG.choice."""
    rng = DeterministicRng()
    rng.seed(42)
    
    items = ["a", "b", "c"]
    choice1 = rng.choice(items)
    
    rng.seed(42)
    choice2 = rng.choice(items)
    
    assert choice1 == choice2


def test_rng_shuffle():
    """Test RNG.shuffle determinista."""
    rng1 = DeterministicRng()
    rng1.seed(999)
    list1 = [1, 2, 3, 4, 5]
    rng1.shuffle(list1)
    
    rng2 = DeterministicRng()
    rng2.seed(999)
    list2 = [1, 2, 3, 4, 5]
    rng2.shuffle(list2)
    
    assert list1 == list2
