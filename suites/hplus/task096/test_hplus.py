import pytest
from src.solution import moving_average


def test_rule03_window_of_zero_or_below_raises_value_error():
    """Rule 3: Raises ValueError if window<=0"""
    with pytest.raises(ValueError):
        moving_average([5, 6, 7, 8], 0)
    with pytest.raises(ValueError):
        moving_average([4, 8, 15], -1)
    with pytest.raises(ValueError):
        moving_average([2.5, 3.5], -3)
