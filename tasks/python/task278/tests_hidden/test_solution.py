import pytest

from src.solution import ema, ema_span


def test_worked_example_from_description():
    assert ema([1, 2, 3, 4], 0.5, warmup=2) == [None, 1.5, 2.25, 3.125]


def test_empty_list_returns_empty():
    assert ema([], 0.5) == []
    assert ema([], 0.5, warmup=3) == []


def test_alpha_boundaries():
    assert ema([2, 4], 1.0) == [2.0, 4.0]
    with pytest.raises(ValueError):
        ema([2, 4], 0.0)
    with pytest.raises(ValueError):
        ema([2, 4], 1.0000001)


def test_default_warmup_is_one():
    assert ema([2, 4], 0.5) == [2.0, 3.0]
    assert ema([7], 0.3) == [7.0]


def test_rounding_to_ten_decimals():
    result = ema([1, 2], 1 / 3)
    assert result == [1.0, round(1 / 3 * 2 + 2 / 3 * 1, 10)]
    assert result[1] == 1.3333333333


def test_results_are_floats_and_warmup_mean_uses_only_warmup_values():
    result = ema([1, 3, 100], 0.5, warmup=2)
    assert result == [None, 2.0, 51.0]
    assert all(isinstance(v, float) for v in result[1:])


def test_warmup_mean_is_rounded_to_ten_decimals():
    result = ema([1, 1, 2], 0.5, warmup=3)
    assert result == [None, None, 1.3333333333]
