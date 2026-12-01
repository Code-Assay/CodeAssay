import math

import pytest

from src.solution import rank

V = [10, 20, 20, 30]


def test_worked_examples():
    assert rank(V) == [1.0, 2.5, 2.5, 4.0]
    assert rank(V, "dense") == [1, 2, 2, 3]
    assert rank(V, "min", descending=True) == [4, 2, 2, 1]
    assert rank(V, "ordinal") == [1, 2, 3, 4]


def test_unknown_method_raises_value_error():
    with pytest.raises(ValueError):
        rank(V, "median")


def test_empty_and_single_value():
    assert rank([]) == []
    assert rank([7.5]) == [1.0]
    assert rank([7.5], "dense") == [1]


def test_all_values_tied():
    assert rank([5, 5, 5]) == [2.0, 2.0, 2.0]
    assert rank([5, 5, 5], "min") == [1, 1, 1]
    assert rank([5, 5, 5], "max") == [3, 3, 3]
    assert rank([5, 5, 5], "dense") == [1, 1, 1]
    assert rank([5, 5, 5], "ordinal") == [1, 2, 3]


def test_descending_with_ordinal_breaks_ties_by_input_order():
    assert rank([20, 30, 20], "ordinal", descending=True) == [2, 1, 3]
    assert rank([20, 30, 20], "average", descending=True) == [2.5, 1.0, 2.5]


def test_mixed_int_and_float_compare_numerically():
    assert rank([1, 1.0, 2]) == [1.5, 1.5, 3.0]
