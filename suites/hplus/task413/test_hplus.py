import math
from decimal import Decimal
from fractions import Fraction

import pytest

from src.solution import grouped_percentiles, percentile


def test_rule01_unsorted_values_are_sorted():
    """Rule 1: percentile sorts the values"""
    assert percentile([30, 10, 20], 50) == 20.0
    assert percentile([5, 3, 8, 1], 0) == 1.0
    assert percentile([5, 3, 8, 1], 100) == 8.0
    assert percentile([4, 1, 3, 2], 50) == 2.5


def test_rule04_exact_rank_returns_the_order_statistic():
    """Rule 4: a rank that lands exactly on an order statistic returns that value itself"""
    inf = float("inf")
    assert percentile([1, inf], 0) == 1.0
    assert percentile([-inf, 5, inf], 50) == 5.0


def test_rule05_interpolation_of_large_finite_values_does_not_overflow():
    """Rule 5: the interpolation between two finite values must not overflow, so percentile([-1e308, 1e308], 0) == -1e308 and percentile([-1e308, 1e308], 50) == 0.0"""
    middle = percentile([-1.2e308, 1.6e308], 50)
    assert math.isfinite(middle)
    assert middle == pytest.approx(2e307)
    quarter = percentile([-1.5e308, 1.5e308], 25)
    assert math.isfinite(quarter)
    assert quarter == pytest.approx(-7.5e307)


def test_rule06_infinite_values_are_accepted():
    """Rule 6: infinite values are accepted"""
    inf = float("inf")
    assert percentile([1, 2, 3, inf], 50) == 2.5
    assert percentile([-inf, 10, 20], 75) == 15.0


def test_rule07_nan_value_raises_value_error():
    """Rule 7: a NaN value raises ValueError"""
    nan = float("nan")
    for values in ([nan], [2.0, nan, 5.0]):
        with pytest.raises(ValueError):
            percentile(values, 50)


def test_rule08_values_that_are_not_a_list_raise_type_error():
    """Rule 8: values must be a [...] list [...] TypeError for a wrong type"""
    for values in ((1, 2, 3), (4.5,)):
        with pytest.raises(TypeError):
            percentile(values, 50)


def test_rule09_element_that_is_not_int_or_float_raises_type_error():
    """Rule 9: list of int or float [...] TypeError for a wrong type"""
    for values in (["7"], [2, None], [Fraction(1, 2), 1], [Decimal("1.5")]):
        with pytest.raises(TypeError):
            percentile(values, 50)


def test_rule10_bool_element_raises_type_error():
    """Rule 10: bool excluded; TypeError for a wrong type"""
    for values in ([False, 2], [1.5, True], [True, False]):
        with pytest.raises(TypeError):
            percentile(values, 50)


def test_rule11_empty_list_raises_value_error():
    """Rule 11: values must be a non-empty list [...] ValueError when empty"""
    for p in (0, 100):
        with pytest.raises(ValueError):
            percentile([], p)


def test_rule18_group_value_that_is_not_a_str_raises_type_error():
    """Rule 18: a group value that is not a str [...] raises TypeError"""
    for bad in (7, None, 2.5, ("a",)):
        with pytest.raises(TypeError):
            grouped_percentiles([{"k": bad, "n": 1.0}], "k", "n", [50])


def test_rule19_value_that_is_not_int_or_float_raises_type_error():
    """Rule 19: or a value that is not int or float [...] raises TypeError"""
    for bad in ("3", None, [1]):
        with pytest.raises(TypeError):
            grouped_percentiles([{"k": "a", "n": 2}, {"k": "a", "n": bad}], "k", "n", [50])


def test_rule20_bool_value_raises_type_error():
    """Rule 20: (bool excluded) raises TypeError"""
    for bad in (False, True):
        with pytest.raises(TypeError):
            grouped_percentiles([{"k": "a", "n": bad}, {"k": "a", "n": 2}], "k", "n", [0, 100])


def test_rule27_results_are_float():
    """Rule 27: to the interpolated value as float"""
    rows = [{"k": "p", "n": 4}, {"k": "p", "n": 6}, {"k": "p", "n": 9}, {"k": "q", "n": 7}]
    result = grouped_percentiles(rows, "k", "n", [0, 50, 100])
    for group in ("p", "q"):
        for p in (0, 50, 100):
            assert isinstance(result[group][p], float)
