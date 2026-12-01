import pytest

from src.solution import ema, ema_span


def test_worked_example_from_description():
    assert ema([1, 2, 3, 4], 0.5, warmup=2) == [None, 1.5, 2.25, 3.125]


def test_ema_span_plain_case():
    assert ema_span([1, 2, 3], 3) == [1.0, 1.5, 2.25]


def test_empty_list_returns_empty():
    assert ema([], 0.5) == []
    assert ema([], 0.5, warmup=3) == []


def test_shorter_than_warmup_returns_all_none():
    assert ema([1, 2], 0.5, warmup=3) == [None, None]


def test_alpha_boundaries():
    assert ema([2, 4], 1.0) == [2.0, 4.0]
    with pytest.raises(ValueError):
        ema([2, 4], 0.0)
    with pytest.raises(ValueError):
        ema([2, 4], 1.0000001)


def test_non_numeric_value_raises_type_error():
    with pytest.raises(TypeError):
        ema([1, "2", 3], 0.5)
    with pytest.raises(TypeError):
        ema([1, None], 0.5)


def test_default_warmup_is_one():
    assert ema([2, 4], 0.5) == [2.0, 3.0]
    assert ema([7], 0.3) == [7.0]


def test_warmup_boundaries():
    with pytest.raises(ValueError):
        ema([1, 2, 3], 0.5, warmup=0)
    assert ema([1, 2, 3], 0.5, warmup=3) == [None, None, 2.0]


def test_rounding_to_ten_decimals():
    result = ema([1, 2], 1 / 3)
    assert result == [1.0, round(1 / 3 * 2 + 2 / 3 * 1, 10)]
    assert result[1] == 1.3333333333


def test_span_below_one_raises_and_span_one_is_alpha_one():
    with pytest.raises(ValueError):
        ema_span([1, 2], 0)
    assert ema_span([1, 5, 9], 1) == [1.0, 5.0, 9.0]


def test_results_are_floats_and_warmup_mean_uses_only_warmup_values():
    result = ema([1, 3, 100], 0.5, warmup=2)
    assert result == [None, 2.0, 51.0]
    assert all(isinstance(v, float) for v in result[1:])


def test_bool_value_raises_type_error():
    with pytest.raises(TypeError):
        ema([1, True], 0.5)
    with pytest.raises(TypeError):
        ema_span([False], 2)


def test_warmup_mean_is_rounded_to_ten_decimals():
    result = ema([1, 1, 2], 0.5, warmup=3)
    assert result == [None, None, 1.3333333333]


def test_rounding_is_output_only_and_not_fed_back_into_the_recurrence():
    assert ema([-3, 8, 6, 5, 7, -1], 1 / 3) == [-3.0, 0.6666666667, 2.4444444444, 3.2962962963, 4.5308641975, 2.6872427984]
