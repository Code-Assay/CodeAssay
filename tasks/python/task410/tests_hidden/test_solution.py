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


def test_invalid_window_and_values():
    for bad in (0, -1, True, 2.0):
        with pytest.raises(ValueError):
            RollingStats(bad)
    r = RollingStats(2)
    for bad in ("1", None, True):
        with pytest.raises(TypeError):
            r.push(bad)
    assert r.count == 0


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


def test_values_returns_copy():
    r = RollingStats(3)
    r.push(1)
    got = r.values()
    got.append(99)
    assert r.values() == [1]


def test_non_finite_values_are_rejected_and_not_held():
    r = RollingStats(1)
    r.push(1)
    for bad in (float("inf"), float("-inf"), float("nan")):
        with pytest.raises(ValueError):
            r.push(bad)
    assert r.values() == [1] and r.count == 1
    assert r.mean == 1.0 and r.std == 0.0 and r.min == 1 and r.max == 1
