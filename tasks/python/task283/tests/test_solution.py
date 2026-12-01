import math

import pytest

from src.solution import rank

V = [10, 20, 20, 30]


def test_worked_examples():
    assert rank(V) == [1.0, 2.5, 2.5, 4.0]
    assert rank(V, "dense") == [1, 2, 2, 3]
    assert rank(V, "min", descending=True) == [4, 2, 2, 1]
    assert rank(V, "ordinal") == [1, 2, 3, 4]


def test_no_ties_all_methods_agree():
    for method in ("average", "min", "max", "dense", "ordinal"):
        assert [int(r) for r in rank([3, 1, 2], method)] == [3, 1, 2]


def test_unknown_method_raises_value_error():
    with pytest.raises(ValueError):
        rank(V, "median")


def test_max_method_and_average_returns_floats():
    assert rank(V, "max") == [1, 3, 3, 4]
    assert all(isinstance(r, float) for r in rank(V))
    assert all(isinstance(r, int) for r in rank(V, "min"))


def test_empty_and_single_value():
    assert rank([]) == []
    assert rank([7.5]) == [1.0]
    assert rank([7.5], "dense") == [1]


def test_nan_raises_value_error():
    with pytest.raises(ValueError):
        rank([1.0, math.nan])


def test_all_values_tied():
    assert rank([5, 5, 5]) == [2.0, 2.0, 2.0]
    assert rank([5, 5, 5], "min") == [1, 1, 1]
    assert rank([5, 5, 5], "max") == [3, 3, 3]
    assert rank([5, 5, 5], "dense") == [1, 1, 1]
    assert rank([5, 5, 5], "ordinal") == [1, 2, 3]


def test_bool_and_str_values_raise_type_error():
    with pytest.raises(TypeError):
        rank([1, True])
    with pytest.raises(TypeError):
        rank(["1", 2])


def test_descending_with_ordinal_breaks_ties_by_input_order():
    assert rank([20, 30, 20], "ordinal", descending=True) == [2, 1, 3]
    assert rank([20, 30, 20], "average", descending=True) == [2.5, 1.0, 2.5]


def test_dense_skips_no_positions_with_multiple_groups():
    assert rank([1, 1, 2, 2, 2, 3], "dense") == [1, 1, 2, 2, 2, 3]
    assert rank([1, 1, 2, 2, 2, 3], "min") == [1, 1, 3, 3, 3, 6]
    assert rank([1, 1, 2, 2, 2, 3], "max") == [2, 2, 5, 5, 5, 6]


def test_mixed_int_and_float_compare_numerically():
    assert rank([1, 1.0, 2]) == [1.5, 1.5, 3.0]


def test_negative_and_large_values():
    assert rank([-5, 1e9, -5, 0], "min") == [1, 4, 1, 3]
