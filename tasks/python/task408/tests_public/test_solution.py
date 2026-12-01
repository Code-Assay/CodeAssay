import random

import pytest

from src.solution import assign, quantile_bins


def test_single_bin_and_single_value():
    assert quantile_bins([3, 1, 2], 1) == [(1.0, 3.0)]
    assert quantile_bins([5], 1) == [(5.0, 5.0)]
    assert assign([5], [(5.0, 5.0)]) == [0]


def test_interpolated_edges():
    assert quantile_bins([1, 2, 3, 4], 3) == [(1.0, 2.0), (2.0, 3.0), (3.0, 4.0)]
    assert quantile_bins([1, 2, 3, 4, 5], 2) == [(1.0, 3.0), (3.0, 5.0)]
    assert quantile_bins([0, 2, 4, 6, 8, 10], 4) == [(0.0, 2.5), (2.5, 5.0), (5.0, 7.5), (7.5, 10.0)]


def test_assign_boundaries():
    bins = [(0.0, 1.0), (1.0, 2.0), (2.0, 3.0)]
    assert assign([0, 0.5, 1, 1.999, 2, 3], bins) == [0, 0, 1, 1, 2, 2]
    for bad in (-0.1, 3.1):
        with pytest.raises(ValueError):
            assign([bad], bins)
    assert assign([], bins) == []


def test_counts_differ_by_at_most_one_on_random_data():
    rng = random.Random(7)
    values = [rng.random() for _ in range(1000)]
    for k in (3, 7, 10):
        bins = quantile_bins(values, k)
        counts = [0] * k
        for index in assign(values, bins):
            counts[index] += 1
        assert sum(counts) == 1000
        assert max(counts) - min(counts) <= 1


def test_negative_and_mixed_types():
    bins = quantile_bins([-4, -2, 0, 2.5, 4], 2)
    assert bins == [(-4.0, 0.0), (0.0, 4.0)]
    assert assign([-4, -0.0, 4], bins) == [0, 1, 1]


def test_assign_requires_contiguous_bins():
    assert assign([1.5], [(0.0, 1.0), (1.0, 2.0)]) == [1]
    with pytest.raises(ValueError):
        assign([0.5], [(0.0, 1.0), (1.5, 2.0)])
    with pytest.raises(ValueError):
        assign([0.5], [(0.0, 1.0), (0.5, 2.0)])
