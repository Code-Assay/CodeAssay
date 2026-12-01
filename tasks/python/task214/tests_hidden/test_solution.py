from textwrap import dedent

import pytest

from src.solution import magic_numbers


def test_example_from_description():
    src = "LIMIT = 100\ndef f(xs, n=3):\n    y = xs[4] * 7\n    return y * -5\n"
    assert magic_numbers(src) == [(3, 16, "7"), (4, 15, "-5")]


def test_empty_module():
    assert magic_numbers("") == []
    assert magic_numbers("x = 1\n") == []


def test_negative_literal_reported_at_minus_sign():
    src = "a = -5\nb = - 6\nc = 7 - 8\n"
    assert magic_numbers(src) == [(1, 4, "-5"), (2, 4, "-6"), (3, 4, "7"), (3, 8, "8")]
    assert magic_numbers("a = -1\nb = -2\n") == [(2, 4, "-2")]
    assert magic_numbers("a = -1\nb = 2\n") == []
    assert magic_numbers("a = -3\n", {-3}) == []


def test_default_argument_values_skipped():
    src = dedent(
        """
        def f(a=10, *, b=20, c=(30, 40)):
            return a * 50
        g = lambda x=60: x + 70
        async def h(z=80):
            return z
        """
    )
    assert magic_numbers(src) == [(3, 15, "50"), (4, 21, "70")]


def test_indentation_error_raises_syntax_error():
    with pytest.raises(SyntaxError):
        magic_numbers("def f():\nreturn 3\n")


def test_booleans_and_strings_are_not_numbers():
    src = "a = True\nb = False\nc = '5'\nd = 5\n"
    assert magic_numbers(src) == [(4, 4, "5")]


def test_float_hex_and_underscore_literals_keep_source_text():
    src = "a = 1.0\nb = 2.5\nc = 0x1F\nd = 1_000\ne = 3j\n"
    assert magic_numbers(src) == [(2, 4, "2.5"), (3, 4, "0x1F"), (4, 4, "1_000"), (5, 4, "3j")]


def test_constant_after_non_assignment_statement_is_still_exempt():
    src = "import os\nLIMIT = 42\n"
    assert magic_numbers(src) == []
