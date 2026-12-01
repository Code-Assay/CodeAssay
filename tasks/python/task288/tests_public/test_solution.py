import math

import pytest

from src.solution import EmpiricalDistribution


def test_quantile_endpoints_are_min_and_max():
    d = EmpiricalDistribution([9, 3, 7])
    assert d.quantile(0) == 3
    assert d.quantile(1) == 9
    assert d.min == 3 and d.max == 9 and d.n == 3


def test_duplicates_collapse_in_ecdf_points_and_cdf_counts_all():
    d = EmpiricalDistribution([2, 2, 2, 5])
    assert d.ecdf_points() == [(2, 0.75), (5, 1.0)]
    assert d.cdf(2) == 0.75
    assert d.sf(2) == 0.25


def test_q_outside_range_raises_value_error():
    d = EmpiricalDistribution([1, 2])
    for q in (-0.01, 1.01, True):
        with pytest.raises(ValueError):
            d.quantile(q)


def test_nan_and_non_number_samples_rejected():
    with pytest.raises(ValueError):
        EmpiricalDistribution([1.0, math.nan])
    with pytest.raises(TypeError):
        EmpiricalDistribution([1, "2"])
    with pytest.raises(TypeError):
        EmpiricalDistribution([True])


def test_cdf_above_max_and_below_min():
    d = EmpiricalDistribution([5, 6])
    assert d.cdf(100) == 1.0
    assert d.sf(100) == 0.0
    assert d.cdf(-100) == 0.0


def test_whole_number_positions_return_the_order_statistic_even_beside_infinity():
    d = EmpiricalDistribution([1, float("inf")])
    assert d.quantile(0) == 1.0
    assert d.quantile(1) == math.inf
    assert EmpiricalDistribution([1, 2, 3]).quantile(0.5) == 2.0
