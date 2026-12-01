import random
import time

import pytest

from src.solution import SegmentTree


def test_worked_example():
    t = SegmentTree([1, 3, 5, 7])
    assert t.query(1, 3) == 8
    t.set(1, 10)
    assert t.query(0, 4) == 23
    assert t.lowest_prefix(11) == 1
    assert t.lowest_prefix(24) == -1


def test_add_and_get():
    t = SegmentTree([2, 2, 2])
    t.add(2, 5)
    assert t.get(2) == 7
    assert t.total == 11


def test_empty_values_raise_value_error():
    with pytest.raises(ValueError):
        SegmentTree([])


def test_query_boundaries_and_empty_range():
    t = SegmentTree([4, 1, 9])
    assert t.query(0, 3) == 14
    assert t.query(2, 2) == 0
    assert t.query(2, 3) == 9


def test_single_element_tree():
    t = SegmentTree([5])
    assert t.query(0, 1) == 5
    assert t.lowest_prefix(5) == 0
    assert t.lowest_prefix(6) == -1


def test_invalid_query_ranges_raise_value_error():
    t = SegmentTree([1, 2, 3])
    for lo, hi in ((2, 1), (-1, 2), (0, 4)):
        with pytest.raises(ValueError):
            t.query(lo, hi)


def test_lowest_prefix_with_zeros_and_exact_boundary():
    t = SegmentTree([0, 0, 3, 0, 2])
    assert t.lowest_prefix(1) == 2
    assert t.lowest_prefix(3) == 2
    assert t.lowest_prefix(4) == 4
    assert t.lowest_prefix(0) == 0


def test_index_errors_and_negative_index():
    t = SegmentTree([1, 2])
    for bad in (2, -1, True):
        with pytest.raises(IndexError):
            t.get(bad)
        with pytest.raises(IndexError):
            t.set(bad, 0)


def test_matches_brute_force_on_random_operations():
    rng = random.Random(3)
    values = [rng.randint(0, 20) for _ in range(37)]
    t = SegmentTree(list(values))
    for _ in range(500):
        if rng.random() < 0.5:
            i = rng.randrange(37)
            v = rng.randint(0, 20)
            values[i] = v
            t.set(i, v)
        else:
            lo = rng.randint(0, 37)
            hi = rng.randint(lo, 37)
            assert t.query(lo, hi) == sum(values[lo:hi])
    for target in range(0, sum(values) + 2):
        expected = next((i for i in range(37) if sum(values[:i + 1]) >= target), -1)
        assert t.lowest_prefix(target) == expected


def test_non_number_values_raise_type_error():
    with pytest.raises(TypeError):
        SegmentTree([1, "2"])
    with pytest.raises(TypeError):
        SegmentTree([True])
    with pytest.raises(TypeError):
        SegmentTree([1]).set(0, "x")


def test_floats_are_supported():
    t = SegmentTree([0.5, 0.25, 0.25])
    assert t.query(0, 3) == pytest.approx(1.0)
    assert t.lowest_prefix(0.7) == 1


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


def test_add_rejects_bool_and_non_number_delta():
    t = SegmentTree([1, 2])
    with pytest.raises(TypeError):
        t.add(0, True)
    with pytest.raises(TypeError):
        t.add(1, "x")
    assert t.get(0) == 1 and t.total == 3


def test_index_equal_to_the_length_is_out_of_range():
    tree = SegmentTree([1, 2, 3])
    with pytest.raises(IndexError):
        tree.get(3)
    with pytest.raises(IndexError):
        tree.set(3, 1)


def test_query_rejects_bool_and_non_int_bounds():
    tree = SegmentTree([1, 2, 3])
    for bad in (True, 1.0, "1"):
        with pytest.raises(ValueError):
            tree.query(bad, 2)
        with pytest.raises(ValueError):
            tree.query(0, bad)
