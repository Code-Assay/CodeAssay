import math
import random
import statistics

import pytest

from src.solution import RollingStats


def test_worked_example():
    r = RollingStats(3)
    for x in (1, 2, 3, 4):
        r.push(x)
    assert r.values() == [2, 3, 4]
    assert r.mean == 3.0 and r.min == 2 and r.max == 4 and r.count == 3
    assert r.std == pytest.approx(math.sqrt(2 / 3))


def test_empty_window_raises_but_count_is_zero():
    r = RollingStats(2)
    assert r.count == 0 and r.values() == []
    for name in ("mean", "min", "max", "std"):
        with pytest.raises(ValueError):
            getattr(r, name)


def test_invalid_window_and_values():
    for bad in (0, -1, True, 2.0):
        with pytest.raises(ValueError):
            RollingStats(bad)
    r = RollingStats(2)
    for bad in ("1", None, True):
        with pytest.raises(TypeError):
            r.push(bad)
    assert r.count == 0


def test_window_of_one():
    r = RollingStats(1)
    for x in (5, -1, 7):
        r.push(x)
        assert r.mean == x and r.min == x and r.max == x and r.std == 0.0
    assert r.values() == [7]


def test_min_max_track_expiry():
    r = RollingStats(3)
    for x in (9, 1, 5):
        r.push(x)
    assert (r.min, r.max) == (1, 9)
    r.push(4)
    assert (r.min, r.max) == (1, 5)
    r.push(2)
    assert (r.min, r.max) == (2, 5)
    r.push(3)
    assert (r.min, r.max) == (2, 4)


def test_duplicate_values_do_not_break_min_max():
    r = RollingStats(2)
    for x in (3, 3, 3, 1, 1):
        r.push(x)
    assert (r.min, r.max) == (1, 1)
    r.push(8)
    assert (r.min, r.max) == (1, 8)
    r.push(8)
    assert (r.min, r.max) == (8, 8)


def test_matches_naive_computation_on_random_data():
    rng = random.Random(3)
    for window in (1, 4, 17):
        r = RollingStats(window)
        history = []
        for _ in range(300):
            x = rng.choice([rng.uniform(-50, 50), rng.randint(-5, 5)])
            r.push(x)
            history.append(x)
            held = history[-window:]
            assert r.values() == held
            assert r.count == len(held)
            assert r.mean == pytest.approx(statistics.fmean(held), abs=1e-9)
            assert r.min == min(held) and r.max == max(held)
            assert r.std == pytest.approx(statistics.pstdev(held), abs=1e-6)


def test_std_is_never_negative_zero_or_nan():
    r = RollingStats(3)
    for x in (0.1, 0.1, 0.1):
        r.push(x)
    assert r.std == 0.0 and not math.isnan(r.std)


def test_values_returns_copy():
    r = RollingStats(3)
    r.push(1)
    got = r.values()
    got.append(99)
    assert r.values() == [1]


def test_mixed_int_and_float_mean():
    r = RollingStats(4)
    for x in (1, 2.5, 3, 3.5):
        r.push(x)
    assert r.mean == 2.5 and r.min == 1 and r.max == 3.5


def test_non_finite_values_are_rejected_and_not_held():
    r = RollingStats(1)
    r.push(1)
    for bad in (float("inf"), float("-inf"), float("nan")):
        with pytest.raises(ValueError):
            r.push(bad)
    assert r.values() == [1] and r.count == 1
    assert r.mean == 1.0 and r.std == 0.0 and r.min == 1 and r.max == 1
