import pytest

from src.solution import SlidingWindowLimiter


def test_rule01_limit_below_one_raises_value_error():
    """Rule 1: The constructor raises ValueError if limit < 1"""
    with pytest.raises(ValueError):
        SlidingWindowLimiter(0, 30.0, lambda: 7.0)
    with pytest.raises(ValueError):
        SlidingWindowLimiter(-7, 30.0, lambda: 7.0)


def test_rule02_window_that_is_not_positive_raises_value_error():
    """Rule 2: or window_seconds <= 0"""
    with pytest.raises(ValueError):
        SlidingWindowLimiter(5, 0, lambda: 7.0)
    with pytest.raises(ValueError):
        SlidingWindowLimiter(5, -2.5, lambda: 7.0)
    with pytest.raises(ValueError):
        SlidingWindowLimiter(5, -60, lambda: 7.0)
