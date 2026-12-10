from decimal import Decimal
from fractions import Fraction

import pytest

from src.solution import RollingStats


def test_rule04_push_returns_none():
    """Rule 04: push(x: float) -> None"""
    r = RollingStats(2)
    assert r.push(1.5) is None
    assert r.push(4) is None
    assert r.push(-2.0) is None


def test_rule06_number_that_is_not_int_or_float_raises_type_error():
    """Rule 06: (int or float [...] TypeError otherwise"""
    r = RollingStats(3)
    for bad in (Fraction(1, 2), Decimal("1.5"), complex(2, 0)):
        with pytest.raises(TypeError):
            r.push(bad)


def test_rule18_reading_a_statistic_of_an_empty_window_raises_value_error():
    """Rule 18: Reading mean, min, max, or std while no value is held raises ValueError"""
    for window in (1, 5):
        r = RollingStats(window)
        with pytest.raises(ValueError):
            r.mean
        with pytest.raises(ValueError):
            r.min
        with pytest.raises(ValueError):
            r.max
        with pytest.raises(ValueError):
            r.std
