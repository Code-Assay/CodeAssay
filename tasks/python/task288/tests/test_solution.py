import math

import pytest

from src.solution import EmpiricalDistribution


def test_worked_example():
    d = EmpiricalDistribution([1, 2, 3, 4])
    assert d.cdf(2) == 0.5
    assert d.cdf(2.5) == 0.5
    assert d.cdf(0) == 0.0
    assert d.quantile(0.5) == 2.5
    assert d.quantile(0.25) == 1.75
    assert d.iqr() == 1.5
    assert d.ecdf_points() == [(1, 0.25), (2, 0.5), (3, 0.75), (4, 1.0)]


def test_quantile_endpoints_are_min_and_max():
    d = EmpiricalDistribution([9, 3, 7])
    assert d.quantile(0) == 3
    assert d.quantile(1) == 9
    assert d.min == 3 and d.max == 9 and d.n == 3


def test_empty_samples_raise_value_error():
    with pytest.raises(ValueError):
        EmpiricalDistribution([])


def test_duplicates_collapse_in_ecdf_points_and_cdf_counts_all():
    d = EmpiricalDistribution([2, 2, 2, 5])
    assert d.ecdf_points() == [(2, 0.75), (5, 1.0)]
    assert d.cdf(2) == 0.75
    assert d.sf(2) == 0.25


def test_single_sample():
    d = EmpiricalDistribution([4.5])
    assert d.quantile(0.3) == 4.5
    assert d.cdf(4.5) == 1.0 and d.cdf(4.4) == 0.0
    assert d.iqr() == 0.0
    assert d.mean == 4.5


def test_q_outside_range_raises_value_error():
    d = EmpiricalDistribution([1, 2])
    for q in (-0.01, 1.01, True):
        with pytest.raises(ValueError):
            d.quantile(q)


def test_interpolation_between_order_statistics():
    d = EmpiricalDistribution([10, 20, 40])
    assert d.quantile(0.5) == 20
    assert d.quantile(0.75) == 30.0
    assert d.quantile(0.1) == pytest.approx(12.0)


def test_nan_and_non_number_samples_rejected():
    with pytest.raises(ValueError):
        EmpiricalDistribution([1.0, math.nan])
    with pytest.raises(TypeError):
        EmpiricalDistribution([1, "2"])
    with pytest.raises(TypeError):
        EmpiricalDistribution([True])


def test_input_list_is_not_modified():
    data = [3, 1, 2]
    EmpiricalDistribution(data)
    assert data == [3, 1, 2]


def test_cdf_above_max_and_below_min():
    d = EmpiricalDistribution([5, 6])
    assert d.cdf(100) == 1.0
    assert d.sf(100) == 0.0
    assert d.cdf(-100) == 0.0


def test_mean_and_iqr_on_larger_sample():
    d = EmpiricalDistribution(list(range(1, 101)))
    assert d.mean == 50.5
    assert d.quantile(0.25) == 25.75
    assert d.quantile(0.75) == 75.25
    assert d.iqr() == 49.5


def test_whole_number_positions_return_the_order_statistic_even_beside_infinity():
    d = EmpiricalDistribution([1, float("inf")])
    assert d.quantile(0) == 1.0
    assert d.quantile(1) == math.inf
    assert EmpiricalDistribution([1, 2, 3]).quantile(0.5) == 2.0


def test_bool_q_raises_value_error():
    with pytest.raises(ValueError):
        EmpiricalDistribution([1, 2]).quantile(False)
