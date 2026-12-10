from fractions import Fraction

import pytest

from src.solution import ema, ema_span


def test_rule01_arguments_are_validated_before_an_empty_or_short_list_returns():
    """Rule 1: ema validates its arguments first"""
    with pytest.raises(ValueError):
        ema([], 0.0)
    with pytest.raises(ValueError):
        ema([], 0.5, warmup=0)
    with pytest.raises(ValueError):
        ema([1, 2], 1.5, warmup=5)


def test_rule03_warmup_below_one_raises_value_error():
    """Rule 3: warmup must be at least 1, otherwise it raises ValueError"""
    with pytest.raises(ValueError):
        ema([4, 5, 6], 0.25, warmup=0)
    with pytest.raises(ValueError):
        ema([4, 5, 6], 0.25, warmup=-2)


def test_rule04_bool_element_raises_type_error():
    """Rule 4: a bool [...] raises TypeError"""
    with pytest.raises(TypeError):
        ema([0.5, True, 2.0], 0.5)
    with pytest.raises(TypeError):
        ema([False], 1.0)
    with pytest.raises(TypeError):
        ema([1, 2, True], 0.25, warmup=2)


def test_rule05_element_of_another_type_raises_type_error():
    """Rule 5: or any other type raises TypeError"""
    with pytest.raises(TypeError):
        ema(["a", "b"], 0.5, warmup=3)
    with pytest.raises(TypeError):
        ema([None], 0.5, warmup=2)
    with pytest.raises(TypeError):
        ema([Fraction(3, 2), 1], 0.5)


def test_rule07_fewer_values_than_warmup_gives_a_list_of_none():
    """Rule 7: If values has fewer than warmup elements the result is a list of None of the same length"""
    assert ema([5.0], 0.25, warmup=2) == [None]
    assert ema([3, 1, 2], 0.5, warmup=4) == [None, None, None]
    assert ema([7, 8], 1.0, warmup=10) == [None, None]


def test_rule13_recurrence_goes_on_from_the_unrounded_value():
    """Rule 13: the rounding applies to the output only and is not fed back into the recurrence"""
    assert ema([9, 2, 8, 10, -2, 3], 0.2, warmup=3) == [None, None, 6.3333333333, 7.0666666667, 5.2533333333, 4.8026666667]
    assert ema([11, 2, 0, -9, 2], 1 / 6) == [11.0, 9.5, 7.9166666667, 5.0972222222, 4.5810185185]


def test_rule14_span_below_one_raises_value_error():
    """Rule 14: ema_span raises ValueError when span < 1"""
    for span in (-1, 0, -4):
        with pytest.raises(ValueError):
            ema_span([4, 5, 6], span)


def test_rule15_ema_span_uses_alpha_two_over_span_plus_one():
    """Rule 15: and otherwise returns ema(values, 2 / (span + 1), 1)"""
    assert ema_span([8, 4, 16], 7) == [8.0, 7.0, 9.25]
    assert ema_span([4, 10, 1], 4) == ema([4, 10, 1], 2 / (4 + 1), 1)
