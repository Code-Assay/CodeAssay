import pytest
from src.solution import sliding_max


def test_rule03_k_larger_than_length_raises_value_error():
    """Rule 3: or k>len(nums)"""
    with pytest.raises(ValueError):
        sliding_max([4, 9, 2], 4)
    with pytest.raises(ValueError):
        sliding_max([7], 5)
    with pytest.raises(ValueError):
        sliding_max([], 1)
