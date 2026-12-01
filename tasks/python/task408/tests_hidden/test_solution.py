import random

import pytest

from src.solution import assign, quantile_bins


def test_worked_example():
    bins = quantile_bins([1, 2, 3, 4, 5, 6, 7, 8], 4)
    assert bins == [(1.0, 2.75), (2.75, 4.5), (4.5, 6.25), (6.25, 8.0)]
    assert assign([1, 2.75, 5, 8], bins) == [0, 1, 2, 3]


def test_edges_are_min_and_max_and_float():
    bins = quantile_bins([10, 0, 5], 2)
    assert bins[0][0] == 0.0 and bins[-1][1] == 10.0
    assert all(isinstance(e, float) for b in bins for e in b)
    assert bins == [(0.0, 5.0), (5.0, 10.0)]


def test_invalid_values_and_k():
    with pytest.raises(ValueError):
        quantile_bins([], 1)
    for bad in ([1, "2"], [True, 2], "12", None):
        with pytest.raises(TypeError):
            quantile_bins(bad, 1)
    for k in (0, -1, True, 1.0):
        with pytest.raises(ValueError):
            quantile_bins([1, 2, 3], k)
    with pytest.raises(ValueError):
        quantile_bins([1, 1, 2], 3)


def test_assign_rejects_bad_bins():
    for bins in ([], [(0.0, 1.0), (2.0, 3.0)], [(1.0, 0.0)], [(0.0, 2.0), (2.0, 1.0)], [(0.0,)]):
        with pytest.raises(ValueError):
            assign([0.5], bins)


def test_repeated_values_collapse_bins():
    bins = quantile_bins([1, 1, 1, 1, 2, 2, 3, 3], 2)
    assert bins == [(1.0, 1.5), (1.5, 3.0)]
    assert assign([1, 2, 3], bins) == [0, 1, 1]


def test_interpolation_in_the_last_interval():
    assert quantile_bins([1, 2, 3, 4], 4) == [(1.0, 1.75), (1.75, 2.5), (2.5, 3.25), (3.25, 4.0)]


def test_non_finite_values_are_rejected():
    bins = [(0.0, 1.0)]
    for bad in (float("nan"), float("inf"), float("-inf")):
        with pytest.raises(ValueError):
            assign([0.5, bad], bins)
        with pytest.raises(ValueError):
            quantile_bins([0, bad, 1], 1)
