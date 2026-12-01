from textwrap import dedent

import pytest

from src.solution import magic_numbers


def test_example_from_description():
    src = "LIMIT = 100\ndef f(xs, n=3):\n    y = xs[4] * 7\n    return y * -5\n"
    assert magic_numbers(src) == [(3, 16, "7"), (4, 15, "-5")]


def test_default_allowed_set_skips_zero_one_two_and_minus_one():
    src = "x = 2 + 3\ny = 0 + 1 + -1 + 4\n"
    assert magic_numbers(src) == [(1, 8, "3"), (2, 17, "4")]


def test_empty_module():
    assert magic_numbers("") == []
    assert magic_numbers("x = 1\n") == []


def test_custom_allowed_set_replaces_default():
    src = "x = 1 + 3\n"
    assert magic_numbers(src, {3}) == [(1, 4, "1")]
    assert magic_numbers(src, set()) == [(1, 4, "1"), (1, 8, "3")]


def test_negative_literal_reported_at_minus_sign():
    src = "a = -5\nb = - 6\nc = 7 - 8\n"
    assert magic_numbers(src) == [(1, 4, "-5"), (2, 4, "-6"), (3, 4, "7"), (3, 8, "8")]
    assert magic_numbers("a = -1\nb = -2\n") == [(2, 4, "-2")]
    assert magic_numbers("a = -1\nb = 2\n") == []
    assert magic_numbers("a = -3\n", {-3}) == []


def test_upper_case_module_assignment_skipped():
    src = dedent(
        """
        MAX_SIZE = 10 * 60
        RATE: float = 0.5
        limit = 9
        def f():
            LOCAL = 42
            return LOCAL
        class C:
            SIZE = 33
        """
    )
    assert magic_numbers(src) == [(4, 8, "9"), (6, 12, "42"), (9, 11, "33")]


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


def test_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        magic_numbers("x = (3 +\n")


def test_indentation_error_raises_syntax_error():
    with pytest.raises(SyntaxError):
        magic_numbers("def f():\nreturn 3\n")


def test_subscript_index_skipped_but_value_checked():
    src = "a = xs[5]\nb = xs[3:9][7]\nc = (ys * 6)[1, 8]\nd = xs[f(4)]\n"
    assert magic_numbers(src) == [(3, 10, "6")]


def test_booleans_and_strings_are_not_numbers():
    src = "a = True\nb = False\nc = '5'\nd = 5\n"
    assert magic_numbers(src) == [(4, 4, "5")]


def test_sorted_by_line_then_col_not_by_traversal_order():
    src = "g(k=8, *[9])\nh(\n    7,\n    6)\n"
    assert magic_numbers(src) == [(1, 4, "8"), (1, 9, "9"), (3, 4, "7"), (4, 4, "6")]


def test_float_hex_and_underscore_literals_keep_source_text():
    src = "a = 1.0\nb = 2.5\nc = 0x1F\nd = 1_000\ne = 3j\n"
    assert magic_numbers(src) == [(2, 4, "2.5"), (3, 4, "0x1F"), (4, 4, "1_000"), (5, 4, "3j")]


def test_tuple_target_and_nested_bodies_are_checked():
    src = dedent(
        """
        A, B = 3, 4
        def outer():
            def inner():
                return 5
            return inner
        class C:
            def m(self):
                return 6
        """
    )
    assert magic_numbers(src) == [(2, 7, "3"), (2, 10, "4"), (5, 15, "5"), (9, 15, "6")]


def test_constant_after_non_assignment_statement_is_still_exempt():
    src = "import os\nLIMIT = 42\n"
    assert magic_numbers(src) == []


def test_same_line_literals_are_ordered_by_column_not_text():
    found = magic_numbers("f(4, 30)\n", allowed=set())
    assert [entry[2] for entry in found] == ["4", "30"]
