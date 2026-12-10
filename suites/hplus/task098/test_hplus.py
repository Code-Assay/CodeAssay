import pytest
from src.solution import pearson_r


def test_rule03_different_lengths_raise_value_error():
    """Rule 3: Raises ValueError if lengths differ"""
    with pytest.raises(ValueError):
        pearson_r([1, 2, 3, 4], [2, 4, 6])
    with pytest.raises(ValueError):
        pearson_r([3, 1, 2], [1, 2, 3, 4, 5])


def test_rule04_fewer_than_two_elements_raise_value_error():
    """Rule 4: Raises ValueError if [...] fewer than 2 elements"""
    with pytest.raises(ValueError):
        pearson_r([], [])
    with pytest.raises(ValueError):
        pearson_r([4.5], [7])
