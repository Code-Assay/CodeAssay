import pytest

from src.solution import max_subarray


def test_rule06_tie_goes_to_the_smallest_start_index():
    """Rule 6: tie-break when several subarrays share the maximum sum is smallest start index"""
    assert max_subarray([0, 4]) == (4, 0, 1)
    assert max_subarray([2, -2, 3]) == (3, 0, 2)
    assert max_subarray([3, -5, 3]) == (3, 0, 0)


def test_rule08_empty_list_raises_value_error():
    """Rule 8: raises ValueError if nums is empty"""
    with pytest.raises(ValueError):
        max_subarray([])
