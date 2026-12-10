import pytest
from src.solution import transpose


def test_rule03_rows_of_different_lengths_raise_value_error():
    """Rule 3: or rows have different lengths"""
    with pytest.raises(ValueError):
        transpose([[1, 2, 3], [4, 5]])
    with pytest.raises(ValueError):
        transpose([[7], [8, 9], [10]])


def test_rule04_worked_example():
    """Rule 4: Example: transpose([[1,2,3],[4,5,6]]) -> [[1,4],[2,5],[3,6]]"""
    assert transpose([[1, 2, 3], [4, 5, 6]]) == [[1, 4], [2, 5], [3, 6]]
