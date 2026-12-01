import pytest

from src.solution import ema, ema_span


def test_ema_span_plain_case():
    assert ema_span([1, 2, 3], 3) == [1.0, 1.5, 2.25]


def test_shorter_than_warmup_returns_all_none():
    assert ema([1, 2], 0.5, warmup=3) == [None, None]


def test_non_numeric_value_raises_type_error():
    with pytest.raises(TypeError):
        ema([1, "2", 3], 0.5)
    with pytest.raises(TypeError):
        ema([1, None], 0.5)


def test_warmup_boundaries():
    with pytest.raises(ValueError):
        ema([1, 2, 3], 0.5, warmup=0)
    assert ema([1, 2, 3], 0.5, warmup=3) == [None, None, 2.0]


def test_span_below_one_raises_and_span_one_is_alpha_one():
    with pytest.raises(ValueError):
        ema_span([1, 2], 0)
    assert ema_span([1, 5, 9], 1) == [1.0, 5.0, 9.0]


def test_bool_value_raises_type_error():
    with pytest.raises(TypeError):
        ema([1, True], 0.5)
    with pytest.raises(TypeError):
        ema_span([False], 2)


def test_rounding_is_output_only_and_not_fed_back_into_the_recurrence():
    assert ema([-3, 8, 6, 5, 7, -1], 1 / 3) == [-3.0, 0.6666666667, 2.4444444444, 3.2962962963, 4.5308641975, 2.6872427984]
