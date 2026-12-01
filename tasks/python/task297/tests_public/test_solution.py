import random
import time

import pytest

from src.solution import IntervalIndex

BASE = [(1, 5), (4, 8), (10, 12)]


def test_endpoints_are_inclusive():
    idx = IntervalIndex(BASE)
    assert idx.stab(1) == [0]
    assert idx.stab(5) == [0, 1]
    assert idx.stab(12) == [2]
    assert idx.overlapping(12, 20) == [2]
    assert idx.overlapping(8, 10) == [1, 2]


def test_add_returns_index_and_is_queryable():
    idx = IntervalIndex(BASE)
    assert idx.add(0, 100) == 3
    assert idx.stab(9) == [3]
    assert idx.covered_length() == 100


def test_add_invalid_interval_does_not_change_index():
    idx = IntervalIndex(BASE)
    with pytest.raises(ValueError):
        idx.add(9, 8)
    assert idx.stab(8.5) == []


def test_covered_length_merges_nested_and_touching_intervals():
    assert IntervalIndex([(0, 10), (2, 3), (10, 15)]).covered_length() == 15
    assert IntervalIndex([(0, 1), (2, 3)]).covered_length() == 2
    assert IntervalIndex([(0, 4), (1, 2), (3, 6), (8, 9)]).covered_length() == 7


def test_large_index_is_fast():
    rng = random.Random(3)
    intervals = []
    for _ in range(50_000):
        a = rng.uniform(0, 1_000_000)
        intervals.append((a, a + rng.uniform(0, 50)))
    idx = IntervalIndex(intervals)
    start = time.perf_counter()
    for _ in range(1_000):
        idx.stab(rng.uniform(0, 1_000_000))
    assert time.perf_counter() - start < 2.0


def test_covered_length_sums_three_disjoint_groups():
    index = IntervalIndex([(0, 1), (10, 12), (20, 23)])
    assert index.covered_length() == 6
    index.add(11, 15)
    assert index.covered_length() == 1 + 5 + 3
