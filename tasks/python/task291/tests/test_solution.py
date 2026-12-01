import random
import time

import pytest

from src.solution import Fenwick


def test_worked_example():
    f = Fenwick(5)
    f.add(1, 3)
    f.add(3, 4)
    assert f.prefix_sum(3) == 7
    assert f.range_sum(2, 3) == 4
    assert f.lower_bound(4) == 3
    assert f.lower_bound(8) == 5
    assert f.lower_bound(0) == 0


def test_get_and_total():
    f = Fenwick(4)
    f.add(0, 2)
    f.add(3, 5)
    assert f.get(0) == 2 and f.get(1) == 0 and f.get(3) == 5
    assert f.total == 7


def test_size_must_be_positive_int():
    for bad in (0, -1, True, 2.0):
        with pytest.raises(ValueError):
            Fenwick(bad)


def test_lower_bound_boundaries_exact_and_one_more():
    f = Fenwick(6)
    for i, v in enumerate([1, 0, 2, 0, 0, 3]):
        f.add(i, v)
    assert f.lower_bound(1) == 0
    assert f.lower_bound(2) == 2
    assert f.lower_bound(3) == 2
    assert f.lower_bound(4) == 5
    assert f.lower_bound(6) == 5
    assert f.lower_bound(7) == 6


def test_single_element_tree():
    f = Fenwick(1)
    assert f.lower_bound(1) == 1
    f.add(0, 4)
    assert f.prefix_sum(0) == 4
    assert f.lower_bound(4) == 0
    assert f.lower_bound(5) == 1


def test_negative_result_and_bad_range_raise_value_error():
    f = Fenwick(3)
    f.add(0, 1)
    with pytest.raises(ValueError):
        f.add(0, -2)
    assert f.get(0) == 1
    with pytest.raises(ValueError):
        f.range_sum(2, 1)


def test_matches_brute_force_on_random_operations():
    rng = random.Random(7)
    n = 41
    values = [0] * n
    f = Fenwick(n)
    for _ in range(600):
        i = rng.randrange(n)
        d = rng.randint(-values[i], 9)
        values[i] += d
        f.add(i, d)
        assert f.prefix_sum(i) == sum(values[: i + 1])
    lo = rng.randrange(n)
    hi = rng.randrange(lo, n)
    assert f.range_sum(lo, hi) == sum(values[lo: hi + 1])
    for target in range(0, sum(values) + 2):
        expected = next((i for i in range(n) if sum(values[: i + 1]) >= target), n)
        assert f.lower_bound(target) == expected


def test_index_errors():
    f = Fenwick(3)
    for bad in (3, -1, True, 1.0):
        with pytest.raises(IndexError):
            f.get(bad)
        with pytest.raises(IndexError):
            f.add(bad, 1)
        with pytest.raises(IndexError):
            f.prefix_sum(bad)


def test_add_delta_zero_and_subtract_back_to_zero():
    f = Fenwick(2)
    f.add(1, 5)
    f.add(1, 0)
    f.add(1, -5)
    assert f.get(1) == 0
    assert f.total == 0


def test_size_not_power_of_two_lower_bound_reaches_last_index():
    f = Fenwick(7)
    f.add(6, 1)
    assert f.lower_bound(1) == 6
    assert f.lower_bound(2) == 7


def test_speed_200k_operations():
    n = 100_000
    f = Fenwick(n)
    rng = random.Random(2)
    start = time.perf_counter()
    for _ in range(200_000):
        r = rng.random()
        if r < 0.4:
            f.add(rng.randrange(n), rng.randint(0, 3))
        elif r < 0.8:
            f.prefix_sum(rng.randrange(n))
        else:
            f.lower_bound(rng.randint(0, 300_000))
    assert time.perf_counter() - start < 2.0


def test_floats_supported():
    f = Fenwick(3)
    f.add(0, 0.5)
    f.add(2, 0.25)
    assert f.total == pytest.approx(0.75)
    assert f.lower_bound(0.6) == 2


def test_range_sum_single_element_and_from_zero():
    f = Fenwick(4)
    for i, v in enumerate([3, 1, 4, 1]):
        f.add(i, v)
    assert f.range_sum(2, 2) == 4
    assert f.range_sum(0, 3) == 9
    assert f.range_sum(0, 0) == 3


def test_get_is_exact_for_floats_of_mixed_magnitude():
    f = Fenwick(3)
    f.add(0, 1e16)
    f.add(1, 1.0)
    assert f.get(1) == 1.0
    f.add(1, -1.0)
    assert f.get(1) == 0.0
    with pytest.raises(ValueError):
        f.add(1, -1.0)


def test_index_equal_to_size_is_rejected_and_lower_bound_past_total_returns_size():
    f = Fenwick(4)
    with pytest.raises(IndexError):
        f.get(4)
    with pytest.raises(IndexError):
        f.add(4, 1)
    for i in range(4):
        f.add(i, 1)
    assert f.lower_bound(4) == 3
    assert f.lower_bound(5) == 4
