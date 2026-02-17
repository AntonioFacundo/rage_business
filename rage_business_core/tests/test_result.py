"""Tests para Result."""

from rage_business_core.core_types.result import Result


def test_result_ok():
    """Test Result.ok."""
    r = Result.ok(42)
    assert r.is_ok()
    assert not r.is_err()
    assert r.unwrap() == 42


def test_result_err():
    """Test Result.err."""
    r = Result.err("error message")
    assert r.is_err()
    assert not r.is_ok()
    assert r.unwrap_err() == "error message"


def test_result_map():
    """Test Result.map."""
    r = Result.ok(5)
    mapped = r.map(lambda x: x * 2)
    assert mapped.is_ok()
    assert mapped.unwrap() == 10


def test_result_map_err():
    """Test Result.map_err."""
    r = Result.err("error")
    mapped = r.map_err(lambda e: f"prefix: {e}")
    assert mapped.is_err()
    assert mapped.unwrap_err() == "prefix: error"


def test_result_and_then():
    """Test Result.and_then (flatMap)."""
    r = Result.ok(5)
    chained = r.and_then(lambda x: Result.ok(x * 2))
    assert chained.is_ok()
    assert chained.unwrap() == 10
