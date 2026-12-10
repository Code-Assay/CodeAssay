import math

import pytest

from src.solution import EmpiricalDistribution


def test_rule04_sf_is_one_minus_cdf():
    """Rule 4: sf(x) -> float returns 1 - cdf(x)"""
    d = EmpiricalDistribution([8, 4, 1, 4])
    assert d.sf(4) == pytest.approx(0.25)
    assert d.sf(1) == pytest.approx(0.75)
    assert d.sf(0) == pytest.approx(1.0)


def test_rule06_whole_position_beside_an_infinite_neighbor():
    """Rule 6: when p is a whole number the result is exactly sorted[p] with no interpolation term, so an infinite neighbor does not change it"""
    assert EmpiricalDistribution([6, float("inf"), 2]).quantile(0.5) == 6
    assert EmpiricalDistribution([4, float("inf")]).quantile(0) == 4
    assert EmpiricalDistribution([0, 10, 20, 30, float("inf")]).quantile(0.75) == 30


def test_rule09_repeated_values_are_listed_once():
    """Rule 9: each distinct sample value"""
    points = EmpiricalDistribution([7, 3, 7, 3]).ecdf_points()
    assert [value for value, _ in points] == [3, 7]
    assert [c for _, c in points] == pytest.approx([0.5, 1.0])
    points = EmpiricalDistribution([9, 1.5, 4, 1.5, 9, 1.5, 4, 1.5]).ecdf_points()
    assert [value for value, _ in points] == [1.5, 4, 9]
    assert [c for _, c in points] == pytest.approx([0.5, 0.75, 1.0])


def test_rule11_n_is_the_sample_count():
    """Rule 11: Properties n (sample count)"""
    assert EmpiricalDistribution([4, 4, 4, 4, 1]).n == 5
    assert EmpiricalDistribution([2.5]).n == 1


def test_rule12_min_is_the_smallest_sample():
    """Rule 12: min"""
    assert EmpiricalDistribution([4, -2, 11, 0]).min == -2
    assert EmpiricalDistribution([6.5, 6.25]).min == 6.25


def test_rule13_max_is_the_largest_sample():
    """Rule 13: max"""
    assert EmpiricalDistribution([4, -2, 11, 0]).max == 11
    assert EmpiricalDistribution([6.5, 6.25]).max == 6.5


def test_rule16_nan_sample_raises_value_error():
    """Rule 16: a NaN sample"""
    with pytest.raises(ValueError):
        EmpiricalDistribution([math.nan])
    with pytest.raises(ValueError):
        EmpiricalDistribution([0.5, float("nan"), 1.5])


def test_rule17_q_outside_the_unit_interval_raises_value_error():
    """Rule 17: or q outside [0, 1]"""
    d = EmpiricalDistribution([3, 1, 2])
    for q in (2, -1, 1.5, -0.5):
        with pytest.raises(ValueError):
            d.quantile(q)


def test_rule19_sample_that_is_not_a_number_raises_type_error():
    """Rule 19: a sample that is not an int or float [...] raises TypeError"""
    with pytest.raises(TypeError):
        EmpiricalDistribution(["2.5"])
    with pytest.raises(TypeError):
        EmpiricalDistribution(["a", "b"])
    with pytest.raises(TypeError):
        EmpiricalDistribution([None])
