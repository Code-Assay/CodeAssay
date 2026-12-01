import random
import time

import pytest

from src.solution import IntervalIndex

BASE = [(1, 5), (4, 8), (10, 12)]


def test_worked_example():
    idx = IntervalIndex(BASE)
    assert idx.stab(4.5) == [0, 1]
    assert idx.stab(9) == []
    assert idx.overlapping(9, 11) == [2]
    assert idx.overlapping(5, 10) == [0, 1, 2]
    assert idx.covered_length() == 9


def test_invalid_intervals_raise():
    with pytest.raises(ValueError):
        IntervalIndex([(5, 1)])
    with pytest.raises(TypeError):
        IntervalIndex([(True, 2)])
    with pytest.raises(TypeError):
        IntervalIndex([("1", 2)])
    with pytest.raises(ValueError):
        IntervalIndex(BASE).overlapping(3, 2)


def test_empty_index_and_point_intervals():
    idx = IntervalIndex([])
    assert idx.stab(0) == [] and idx.covered_length() == 0.0
    idx = IntervalIndex([(3, 3)])
    assert idx.stab(3) == [0] and idx.stab(3.1) == [] and idx.covered_length() == 0.0


def test_matches_brute_force_on_random_data():
    rng = random.Random(5)
    intervals = []
    for _ in range(200):
        a = rng.uniform(0, 100)
        intervals.append((a, a + rng.uniform(0, 10)))
    idx = IntervalIndex(intervals)
    for _ in range(300):
        p = rng.uniform(-5, 110)
        assert idx.stab(p) == [i for i, (s, e) in enumerate(intervals) if s <= p <= e]
        lo = rng.uniform(-5, 110)
        hi = lo + rng.uniform(0, 5)
        assert idx.overlapping(lo, hi) == [i for i, (s, e) in enumerate(intervals) if s <= hi and e >= lo]


def test_stab_returns_input_indices_not_sorted_positions():
    idx = IntervalIndex([(10, 20), (0, 30), (15, 16)])
    assert idx.stab(15) == [0, 1, 2]
    assert idx.stab(25) == [1]


def test_negative_and_integer_bounds():
    idx = IntervalIndex([(-10, -5), (-6, 0)])
    assert idx.stab(-6) == [0, 1]
    assert idx.overlapping(-100, -10) == [0]
    assert idx.covered_length() == 10


def test_non_finite_bounds_and_malformed_entries_are_rejected():
    for bad in (float("nan"), float("inf")):
        with pytest.raises(ValueError):
            IntervalIndex([(0, bad)])
        with pytest.raises(ValueError):
            IntervalIndex([(bad, 0)])
    for bad in ([(1, 2, 3)], [(1,)], [5], ["ab"]):
        with pytest.raises(TypeError):
            IntervalIndex(bad)
    idx = IntervalIndex([(0, 1)])
    with pytest.raises(ValueError):
        idx.add(float("nan"), 1)
    assert idx.stab(0.5) == [0]
