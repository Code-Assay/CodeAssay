import pytest

from src.solution import fib


def test_rule03_negative_n_raises_value_error():
    """Rule 3: Raises ValueError for n < 0"""
    with pytest.raises(ValueError):
        fib(-5)
    with pytest.raises(ValueError):
        fib(-100)
