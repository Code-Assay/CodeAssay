import math

import pytest

from src.solution import format_number, parse_number


def test_worked_examples():
    assert format_number(-1234567.891) == "-1,234,567.89"
    assert format_number(1234.5, 0) == "1,234"
    assert format_number(2.5, 0) == "2"
    assert format_number(-0.004) == "0.00"
    assert format_number(-5, 1, negative="parens") == "(5.0)"
    assert format_number(1234.5, 1, ".", ",") == "1.234,5"
    assert parse_number("(1,234.50)") == -1234.5


def test_invalid_arguments_raise():
    with pytest.raises(ValueError):
        format_number(1, -1)
    with pytest.raises(ValueError):
        format_number(1, decimal_mark="")
    with pytest.raises(ValueError):
        format_number(1, thousands=".", decimal_mark=".")
    with pytest.raises(ValueError):
        format_number(1, negative="dash")


def test_trailing_style_and_negative_zero_rule():
    assert format_number(-7.25, 1, negative="trailing") == "7.2-"
    assert format_number(-0.4, 0, negative="parens") == "0"


def test_parse_accepts_all_three_negative_styles():
    assert parse_number("-1,234.5") == -1234.5
    assert parse_number("1,234.5-") == -1234.5
    assert parse_number("(1,234.5)") == -1234.5
    assert parse_number("1.234,5", ".", ",") == 1234.5


def test_round_trip():
    for value in (0, 12, -12.5, 1234567.125, -0.001):
        text = format_number(value, 3)
        assert parse_number(text) == pytest.approx(round(value, 3), abs=1e-9)


def test_empty_thousands_separator_disables_grouping():
    assert format_number(1234567, 0, thousands="") == "1234567"
    assert parse_number("1234567", thousands="") == 1234567.0


def test_bool_decimals_unbalanced_paren_and_exponent_text_rejected():
    with pytest.raises(ValueError):
        format_number(1, True)
    with pytest.raises(ValueError):
        parse_number("(12")
    with pytest.raises(ValueError):
        parse_number("12)")
    with pytest.raises(ValueError):
        parse_number("1e5")
    with pytest.raises(ValueError):
        parse_number("1_000")


def test_repeated_signs_are_rejected():
    for bad in ("--1", "1--", "(-1)", "-(1)"):
        with pytest.raises(ValueError):
            parse_number(bad)
