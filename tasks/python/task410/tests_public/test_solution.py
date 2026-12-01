import math
import random
import statistics

import pytest

from src.solution import RollingStats


def test_empty_window_raises_but_count_is_zero():
    r = RollingStats(2)
    assert r.count == 0 and r.values() == []
    for name in ("mean", "min", "max", "std"):
        with pytest.raises(ValueError):
            getattr(r, name)


def test_window_of_one():
    r = RollingStats(1)
    for x in (5, -1, 7):
        r.push(x)
        assert r.mean == x and r.min == x and r.max == x and r.std == 0.0
    assert r.values() == [7]


def test_duplicate_values_do_not_break_min_max():
    r = RollingStats(2)
    for x in (3, 3, 3, 1, 1):
        r.push(x)
    assert (r.min, r.max) == (1, 1)
    r.push(8)
    assert (r.min, r.max) == (1, 8)
    r.push(8)
    assert (r.min, r.max) == (8, 8)


def test_std_is_never_negative_zero_or_nan():
    r = RollingStats(3)
    for x in (0.1, 0.1, 0.1):
        r.push(x)
    assert r.std == 0.0 and not math.isnan(r.std)


def test_mixed_int_and_float_mean():
    r = RollingStats(4)
    for x in (1, 2.5, 3, 3.5):
        r.push(x)
    assert r.mean == 2.5 and r.min == 1 and r.max == 3.5
