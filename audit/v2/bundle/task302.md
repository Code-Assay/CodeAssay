# task302: Number Formatter

## Description

Implement format_number(value: int | float, decimals: int = 2, thousands: str = ',', decimal_mark: str = '.', negative: str = 'minus') -> str and parse_number(text: str, thousands: str = ',', decimal_mark: str = '.') -> float. format_number converts value with decimal.Decimal(str(value)), rounds it to exactly decimals fractional digits with ROUND_HALF_EVEN, groups the integer digits in threes from the right with the thousands separator, joins the fractional digits with decimal_mark (no mark when decimals is 0), and renders a negative result with negative='minus' as a leading '-', 'parens' as enclosing parentheses, or 'trailing' as a trailing '-'; a value that rounds to zero is never shown as negative. Errors: decimals < 0 (or bool), an empty decimal_mark, thousands equal to decimal_mark, or an unknown negative style raise ValueError; a value that is not an int or float (bool included) raises TypeError; NaN or infinity raises ValueError. Rounding must work for any finite value and any decimals, so a value such as 10**30 or decimals=30 is formatted exactly rather than failing on the default decimal precision. parse_number accepts any of the three negative renderings, removes the thousands separators, replaces decimal_mark by '.', and returns a float; text with other characters, an empty text, both a leading and trailing sign, a repeated sign (two minus signs before or after the digits), or parentheses combined with a sign such as '(-1)', raises ValueError. Example: format_number(-1234567.891) == '-1,234,567.89', format_number(1234.5, 0) == '1,234' (half-even), format_number(2.5, 0) == '2', format_number(-0.004) == '0.00', format_number(-5, 1, negative='parens') == '(5.0)', format_number(1234.5, 1, '.', ',') == '1.234,5', and parse_number('(1,234.50)') == -1234.5.

## Reference solution (src/solution.py)

```python
from decimal import ROUND_HALF_EVEN, Decimal, localcontext

STYLES = ("minus", "parens", "trailing")


def format_number(value, decimals: int = 2, thousands: str = ",", decimal_mark: str = ".", negative: str = "minus") -> str:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("value must be an int or float")
    if isinstance(decimals, bool) or not isinstance(decimals, int) or decimals < 0:
        raise ValueError("decimals must be a non-negative int")
    if not decimal_mark or thousands == decimal_mark:
        raise ValueError("decimal_mark must be non-empty and differ from thousands")
    if negative not in STYLES:
        raise ValueError(f"unknown negative style: {negative!r}")
    number = Decimal(str(value))
    if not number.is_finite():
        raise ValueError("value must be finite")
    quantum = Decimal(1).scaleb(-decimals)
    with localcontext() as ctx:
        ctx.prec = max(ctx.prec, number.adjusted() + decimals + 2, 1)
        rounded = number.quantize(quantum, rounding=ROUND_HALF_EVEN)
    is_negative = rounded < 0
    digits = f"{abs(rounded):f}"
    int_part, _, frac_part = digits.partition(".")
    groups = []
    while len(int_part) > 3:
        groups.insert(0, int_part[-3:])
        int_part = int_part[:-3]
    groups.insert(0, int_part)
    body = thousands.join(groups)
    if decimals:
        body += decimal_mark + frac_part.ljust(decimals, "0")
    if not is_negative:
        return body
    if negative == "minus":
        return "-" + body
    if negative == "parens":
        return "(" + body + ")"
    return body + "-"


def parse_number(text: str, thousands: str = ",", decimal_mark: str = ".") -> float:
    if not isinstance(text, str) or not text.strip():
        raise ValueError("text must be a non-empty str")
    text = text.strip()
    negative = False
    if text.startswith("(") and text.endswith(")"):
        negative, text = True, text[1:-1]
        if text.startswith("-") or text.endswith("-"):
            raise ValueError("parentheses and a sign cannot be combined")
    leading = text.startswith("-")
    trailing = text.endswith("-")
    if leading and trailing:
        raise ValueError("both a leading and a trailing sign")
    if leading:
        negative, text = True, text[1:]
    elif trailing:
        negative, text = True, text[:-1]
    if thousands:
        text = text.replace(thousands, "")
    text = text.replace(decimal_mark, ".", 1)
    if not text or not all(ch.isdigit() or ch == "." for ch in text) or text.count(".") > 1 or text == ".":
        raise ValueError("not a number")
    result = float(text)
    return -result if negative else result
```

## Full test suite (tests/test_solution.py)

```python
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
```
