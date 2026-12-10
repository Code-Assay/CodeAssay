import pytest

from src.solution import weighted_average


def test_rule03_empty_values_raises_value_error():
    """Rule 3: Raise ValueError if `values` is empty"""
    with pytest.raises(ValueError):
        weighted_average([], [1, 2])
    with pytest.raises(ValueError):
        weighted_average([], [0.5])


def test_rule04_empty_weights_raises_value_error():
    """Rule 4: if `weights` is empty"""
    with pytest.raises(ValueError):
        weighted_average([1, 2], [])
    with pytest.raises(ValueError):
        weighted_average([7.5], [])


def test_rule06_negative_weight_is_accepted():
    """Rule 6: Weights may be negative [...] individually"""
    assert weighted_average([10, 20], [3, -1]) == 5.0
    assert weighted_average([4, 1], [-1, -3]) == 1.75


def test_rule07_zero_weight_is_accepted():
    """Rule 7: or zero individually"""
    assert weighted_average([5, 9], [0, 2]) == 9.0
    assert weighted_average([3, 100, 7], [1, 0, 1]) == 5.0


def test_rule08_sum_of_weights_zero_raises_value_error():
    """Rule 8: but if sum(weights) == 0 raise ValueError (message may be any string) rather than dividing by zero"""
    with pytest.raises(ValueError):
        weighted_average([3, 4], [2, -2])
    with pytest.raises(ValueError):
        weighted_average([1, 2, 3], [0, 0, 0])
    with pytest.raises(ValueError):
        weighted_average([5], [0])


def test_rule09_whole_number_result_is_a_float():
    """Rule 9: The return value is always a float, even when the exact result is an integer"""
    assert isinstance(weighted_average([4, 8], [1, 1]), float)
    assert isinstance(weighted_average([7], [3]), float)
    assert isinstance(weighted_average([2, 4, 6], [1, 2, 1]), float)
