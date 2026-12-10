import pytest

from src.solution import lis, lis_length, longest_non_decreasing


def test_rule11_type_error_from_a_comparison_propagates():
    """Rule 11: a TypeError from a comparison propagates"""
    with pytest.raises(TypeError):
        lis([3, "x", 5])
    with pytest.raises(TypeError):
        lis_length(["a", 1, "b"])
    with pytest.raises(TypeError):
        longest_non_decreasing([2.5, None, 1.0])


def test_rule12_bool_values_are_rejected():
    """Rule 12: Values that are bool are rejected with TypeError"""
    with pytest.raises(TypeError):
        lis_length([False, 2, 3])
    with pytest.raises(TypeError):
        lis([4, 7, False])
    with pytest.raises(TypeError):
        lis([True])
    with pytest.raises(TypeError):
        longest_non_decreasing([0, 1, True, 5])
