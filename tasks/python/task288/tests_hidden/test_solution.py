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


def test_empty_samples_raise_value_error():
    with pytest.raises(ValueError):
        EmpiricalDistribution([])


def test_single_sample():
    d = EmpiricalDistribution([4.5])
    assert d.quantile(0.3) == 4.5
    assert d.cdf(4.5) == 1.0 and d.cdf(4.4) == 0.0
    assert d.iqr() == 0.0
    assert d.mean == 4.5


def test_interpolation_between_order_statistics():
    d = EmpiricalDistribution([10, 20, 40])
    assert d.quantile(0.5) == 20
    assert d.quantile(0.75) == 30.0
    assert d.quantile(0.1) == pytest.approx(12.0)


def test_input_list_is_not_modified():
    data = [3, 1, 2]
    EmpiricalDistribution(data)
    assert data == [3, 1, 2]


def test_mean_and_iqr_on_larger_sample():
    d = EmpiricalDistribution(list(range(1, 101)))
    assert d.mean == 50.5
    assert d.quantile(0.25) == 25.75
    assert d.quantile(0.75) == 75.25
    assert d.iqr() == 49.5


def test_bool_q_raises_value_error():
    with pytest.raises(ValueError):
        EmpiricalDistribution([1, 2]).quantile(False)
