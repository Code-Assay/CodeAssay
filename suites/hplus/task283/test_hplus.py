import math

import pytest

from src.solution import rank


def test_rule13_average_ranks_are_floats():
    """Rule 13: The returned numbers are floats for 'average'"""
    for values, descending in (([4, 4, 1, 9, 9, 9], False), ([3], False), ([2.5, -1, 6], True)):
        ranks = rank(values, "average", descending=descending)
        assert len(ranks) == len(values)
        assert all(isinstance(r, float) for r in ranks)


def test_rule14_other_methods_return_ints():
    """Rule 14: and ints for the other methods"""
    values = [2.5, 2.5, -1.0, 7]
    for method in ("min", "max", "dense", "ordinal"):
        for descending in (False, True):
            ranks = rank(values, method, descending=descending)
            assert len(ranks) == len(values)
            assert all(isinstance(r, int) for r in ranks)


def test_rule16_nan_value_raises_value_error():
    """Rule 16: A NaN value raises ValueError"""
    with pytest.raises(ValueError):
        rank([math.nan])
    with pytest.raises(ValueError):
        rank([float("nan"), 2, 1], "dense")
    with pytest.raises(ValueError):
        rank([3, 1.5, math.nan, 3], "ordinal", descending=True)


def test_rule17_value_that_is_not_a_number_raises_type_error():
    """Rule 17: a value that is not an int or float [...] raises TypeError"""
    with pytest.raises(TypeError):
        rank(["b", "a"])
    with pytest.raises(TypeError):
        rank([None], "min")
    with pytest.raises(TypeError):
        rank([(1,), (2,)], "dense")
