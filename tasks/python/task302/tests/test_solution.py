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


def test_grouping_boundaries():
    assert format_number(999, 0) == "999"
    assert format_number(1000, 0) == "1,000"
    assert format_number(1000000, 0) == "1,000,000"


def test_invalid_arguments_raise():
    with pytest.raises(ValueError):
        format_number(1, -1)
    with pytest.raises(ValueError):
        format_number(1, decimal_mark="")
    with pytest.raises(ValueError):
        format_number(1, thousands=".", decimal_mark=".")
    with pytest.raises(ValueError):
        format_number(1, negative="dash")


def test_half_even_rounding_uses_decimal_not_binary():
    assert format_number(0.125, 2) == "0.12"
    assert format_number(0.135, 2) == "0.14"
    assert format_number(1.005, 2) == "1.00"
    assert format_number(3.5, 0) == "4"


def test_trailing_style_and_negative_zero_rule():
    assert format_number(-7.25, 1, negative="trailing") == "7.2-"
    assert format_number(-0.4, 0, negative="parens") == "0"


def test_type_and_non_finite_errors():
    with pytest.raises(TypeError):
        format_number("1")
    with pytest.raises(TypeError):
        format_number(True)
    with pytest.raises(ValueError):
        format_number(math.nan)
    with pytest.raises(ValueError):
        format_number(math.inf)


def test_parse_accepts_all_three_negative_styles():
    assert parse_number("-1,234.5") == -1234.5
    assert parse_number("1,234.5-") == -1234.5
    assert parse_number("(1,234.5)") == -1234.5
    assert parse_number("1.234,5", ".", ",") == 1234.5


def test_parse_rejects_bad_text():
    for bad in ("", "abc", "1,2,3.4.5", "-1-", "1 000", "."):
        with pytest.raises(ValueError):
            parse_number(bad)


def test_round_trip():
    for value in (0, 12, -12.5, 1234567.125, -0.001):
        text = format_number(value, 3)
        assert parse_number(text) == pytest.approx(round(value, 3), abs=1e-9)


def test_zero_decimals_has_no_mark_and_padding_of_fraction():
    assert format_number(5.0, 0) == "5"
    assert format_number(5, 3) == "5.000"
    assert format_number(5.1, 3) == "5.100"


def test_empty_thousands_separator_disables_grouping():
    assert format_number(1234567, 0, thousands="") == "1234567"
    assert parse_number("1234567", thousands="") == 1234567.0


def test_large_ints_and_floats():
    assert format_number(10**15, 0) == "1,000,000,000,000,000"
    assert format_number(1e15, 0) == "1,000,000,000,000,000"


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


def test_large_values_and_many_decimals_do_not_hit_decimal_precision_limits():
    assert format_number(10 ** 30, 0) == "1,000,000,000,000,000,000,000,000,000,000"
    assert format_number(1.5, 30) == "1." + "5" + "0" * 29
    assert format_number(-(10 ** 30), 2, negative="parens") == "(1,000,000,000,000,000,000,000,000,000,000.00)"


def test_repeated_signs_are_rejected():
    for bad in ("--1", "1--", "(-1)", "-(1)"):
        with pytest.raises(ValueError):
            parse_number(bad)


def test_parse_number_rejects_non_str_with_value_error():
    for bad in (5, None, 1.5, b"1"):
        with pytest.raises(ValueError):
            parse_number(bad)
