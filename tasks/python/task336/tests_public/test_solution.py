import textwrap

import pytest

from src.solution import string_concat_in_loops


def check(text):
    return string_concat_in_loops(textwrap.dedent(text).lstrip("\n"))


def test_plain_self_assignment_form():
    assert check("""
    s = "a"
    while cond:
        s = s + "b"
    """) == [(3, "s")]


def test_fstring_and_str_call_initializers():
    assert check("""
    a = f"{1}"
    b = str(2)
    for _ in r:
        a += "x"
        b += "y"
    """) == [(4, "a"), (5, "b")]


def test_concatenation_outside_loops_is_not_reported():
    assert check("""
    s = ""
    s += "a"
    s = s + "b"
    """) == []


def test_nested_function_inside_loop_is_not_scanned():
    assert check("""
    s = ""
    for x in xs:
        def inner():
            s = ""
            s += "a"
        s += "b"
    """) == [(6, "s")]


def test_loop_target_rebinding_and_other_operators():
    assert check("""
    s = ""
    for s in items:
        s += "a"
    t = ""
    for x in xs:
        t *= 2
        t += "q"
    """) == []


def test_empty_module_and_sorted_output():
    assert string_concat_in_loops("") == []
    assert check("""
    b = ""
    a = ""
    while True:
        b += "1"
        a += "2"
    """) == [(4, "b"), (5, "a")]


def test_annotated_rebinding_changes_string_tracking():
    source = (
        "s: str = 'a'\n"
        "t: str\n"
        "u = 'x'\n"
        "u: int = 5\n"
        "for i in range(3):\n"
        "    s += 'b'\n"
        "    u += 1\n"
    )
    assert string_concat_in_loops(source) == [(6, "s")]


def test_tuple_with_as_and_except_as_targets_rebind_names():
    assert check("""
    s = ""
    t = ""
    u = ""
    v = w = ""
    for x in xs:
        s, y = (0, 1)
        s += 1
        with open("f") as t:
            pass
        t += "a"
        try:
            pass
        except ValueError as u:
            pass
        u += "b"
        v += "c"
        w += "d"
    """) == [(16, "v"), (17, "w")]


def test_tuple_assignment_inside_a_loop_does_not_stop_the_scan():
    source = (
        "s = 'a'\n"
        "for i in range(2):\n"
        "    a, b = 1, 2\n"
        "    s += 'x'\n"
    )
    assert string_concat_in_loops(source) == [(4, "s")]
