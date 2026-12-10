import pytest

from src.solution import RateLimitWindow


def test_rule04_now_that_is_not_an_int_raises_value_error():
    """Rule 4: now must be an int [...] otherwise ValueError"""
    window = RateLimitWindow(3, 30)
    for bad in (30.0, 7.25, "12", [5]):
        with pytest.raises(ValueError):
            window.hit("user", bad)


def test_rule05_bool_now_raises_value_error():
    """Rule 5: that is not a bool"""
    window = RateLimitWindow(3, 30)
    with pytest.raises(ValueError):
        window.hit("user", False)
    with pytest.raises(ValueError):
        window.hit("other", True)


def test_rule07_each_key_has_its_own_count_in_a_window():
    """Rule 7: Counts are kept per (key, window start)"""
    window = RateLimitWindow(2, 30)
    assert window.hit("x", 100)["X-RateLimit-Remaining"] == 1
    assert window.hit("y", 101)["X-RateLimit-Remaining"] == 1
    third = window.hit("x", 102)
    assert third["allowed"] is True
    assert third["X-RateLimit-Remaining"] == 0
    assert window.hit("y", 119)["allowed"] is True
    assert window.hit("x", 119)["allowed"] is False
    assert window.hit("z", 119)["allowed"] is True
