import random
import time

import pytest

from src.solution import SegmentTree


def test_add_and_get():
    t = SegmentTree([2, 2, 2])
    t.add(2, 5)
    assert t.get(2) == 7
    assert t.total == 11


def test_query_boundaries_and_empty_range():
    t = SegmentTree([4, 1, 9])
    assert t.query(0, 3) == 14
    assert t.query(2, 2) == 0
    assert t.query(2, 3) == 9


def test_invalid_query_ranges_raise_value_error():
    t = SegmentTree([1, 2, 3])
    for lo, hi in ((2, 1), (-1, 2), (0, 4)):
        with pytest.raises(ValueError):
            t.query(lo, hi)


def test_index_errors_and_negative_index():
    t = SegmentTree([1, 2])
    for bad in (2, -1, True):
        with pytest.raises(IndexError):
            t.get(bad)
        with pytest.raises(IndexError):
            t.set(bad, 0)


def test_non_number_values_raise_type_error():
    with pytest.raises(TypeError):
        SegmentTree([1, "2"])
    with pytest.raises(TypeError):
        SegmentTree([True])
    with pytest.raises(TypeError):
        SegmentTree([1]).set(0, "x")


def test_non_power_of_two_size_and_speed():
    n = 50_000
    t = SegmentTree([1] * n)
    rng = random.Random(1)
    start = time.perf_counter()
    for _ in range(100_000):
        if rng.random() < 0.5:
            t.set(rng.randrange(n), rng.randint(0, 5))
        else:
            t.query(rng.randrange(n), n)
    assert time.perf_counter() - start < 2.0
    assert t.query(0, n) == t.total


def test_index_equal_to_the_length_is_out_of_range():
    tree = SegmentTree([1, 2, 3])
    with pytest.raises(IndexError):
        tree.get(3)
    with pytest.raises(IndexError):
        tree.set(3, 1)
