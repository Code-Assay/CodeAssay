import pytest
from src.solution import describe


def test_rule05_mode_is_the_value_with_the_highest_frequency():
    """Rule 5: mode is the most frequent value"""
    assert describe([5, 7, 7, 9])["mode"] == 7
    assert describe([8, 2, 8, 8, 2, 4])["mode"] == 8


def test_rule08_empty_data_raises_value_error():
    """Rule 8: Raises ValueError for empty data"""
    with pytest.raises(ValueError):
        describe([])


def test_rule09_worked_example():
    """Rule 9: Example: describe([1,2,2,3]) -> {"count":4, "mean":2.0, "median":2.0, "mode":2, "std_dev":0.7071, "min":1, "max":3, "range":2}"""
    assert describe([1, 2, 2, 3]) == {
        "count": 4,
        "mean": 2.0,
        "median": 2.0,
        "mode": 2,
        "std_dev": 0.7071,
        "min": 1,
        "max": 3,
        "range": 2,
    }
