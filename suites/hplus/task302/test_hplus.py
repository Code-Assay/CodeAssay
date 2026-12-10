from decimal import Decimal

import pytest

from src.solution import format_number, parse_number


def test_rule01_float_is_rounded_from_its_decimal_text():
    """Rule 1: format_number converts value with decimal.Decimal(str(value))"""
    assert format_number(2.675, 2) == "2.68"
    assert format_number(1.015, 2) == "1.02"
    assert format_number(8.345, 2) == "8.34"


def test_rule17_value_of_another_type_raises_type_error():
    """Rule 17: a value that is not an int or float [...] raises TypeError"""
    for bad in ("12.5", None, [1], Decimal("1.5")):
        with pytest.raises(TypeError):
            format_number(bad)


def test_rule19_nan_raises_value_error():
    """Rule 19: NaN [...] raises ValueError"""
    with pytest.raises(ValueError):
        format_number(float("nan"))
    with pytest.raises(ValueError):
        format_number(float("nan"), 0, negative="trailing")


def test_rule20_infinity_raises_value_error():
    """Rule 20: infinity raises ValueError"""
    for bad in (float("inf"), float("-inf")):
        with pytest.raises(ValueError):
            format_number(bad)
        with pytest.raises(ValueError):
            format_number(bad, 0)


def test_rule21_large_value_is_formatted_exactly():
    """Rule 21: Rounding must work for any finite value [...] so a value such as 10**30 [...] is formatted exactly rather than failing on the default decimal precision"""
    assert format_number(5 * 10 ** 32, 0) == "500" + ",000" * 10
    assert format_number(-(10 ** 40), 1) == "-10" + ",000" * 13 + ".0"
    assert format_number(-12345 * 10 ** 30, 2, negative="trailing") == "12,345" + ",000" * 10 + ".00-"


def test_rule22_many_decimals_are_formatted_exactly():
    """Rule 22: Rounding must work for [...] any decimals, so [...] decimals=30 is formatted exactly rather than failing on the default decimal precision"""
    assert format_number(0.25, 35) == "0.25" + "0" * 33
    assert format_number(7, 40) == "7." + "0" * 40


def test_rule26_parse_number_returns_a_float():
    """Rule 26: and returns a float"""
    for text in ("12", "1,234", "-7", "(250)", "3-", "0"):
        assert isinstance(parse_number(text), float)


def test_rule28_empty_text_raises_value_error():
    """Rule 28: an empty text [...] raises ValueError"""
    with pytest.raises(ValueError):
        parse_number("")
    with pytest.raises(ValueError):
        parse_number("", thousands=".", decimal_mark=",")


def test_rule29_sign_on_both_sides_raises_value_error():
    """Rule 29: both a leading and trailing sign [...] raises ValueError"""
    for bad in ("-5-", "-1,234.5-", "-0.25-"):
        with pytest.raises(ValueError):
            parse_number(bad)
