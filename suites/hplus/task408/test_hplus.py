from decimal import Decimal
from fractions import Fraction

import pytest

from src.solution import assign, quantile_bins


def test_rule07_values_that_are_not_a_list_raise_type_error():
    """Rule 7: values must be a [...] list [...] TypeError otherwise"""
    with pytest.raises(TypeError):
        quantile_bins((4, 1, 3), 1)
    with pytest.raises(TypeError):
        quantile_bins(range(1, 6), 2)


def test_rule08_item_that_is_not_int_or_float_raises_type_error():
    """Rule 8: list of int or float ([...] TypeError otherwise"""
    with pytest.raises(TypeError):
        quantile_bins([Fraction(1, 2), 1, 2], 1)
    with pytest.raises(TypeError):
        quantile_bins([1.5, Decimal("2.5"), 4], 2)


def test_rule17_value_below_the_first_left_edge_raises_value_error():
    """Rule 17: a value below the first left edge [...] raises ValueError"""
    bins = [(10.0, 20.0), (20.0, 35.0)]
    for low in (9.5, 0, -3):
        with pytest.raises(ValueError):
            assign([low], bins)
    with pytest.raises(ValueError):
        assign([12, 30, 9.999], bins)


def test_rule18_value_above_the_last_right_edge_raises_value_error():
    """Rule 18: or above the last right edge raises ValueError"""
    bins = [(10.0, 20.0), (20.0, 35.0)]
    for high in (35.5, 100):
        with pytest.raises(ValueError):
            assign([high], bins)
    with pytest.raises(ValueError):
        assign([12, 35, 36], bins)


def test_rule20_bins_that_are_not_a_list_raise_value_error():
    """Rule 20: bins must be a [...] list [...] (ValueError)"""
    with pytest.raises(ValueError):
        assign([0.5], ((0.0, 1.0), (1.0, 2.0)))
