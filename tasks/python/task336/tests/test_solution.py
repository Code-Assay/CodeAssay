import textwrap

import pytest

from src.solution import string_concat_in_loops


def check(text):
    return string_concat_in_loops(textwrap.dedent(text).lstrip("\n"))


def test_worked_examples():
    assert string_concat_in_loops("s = ''\nfor x in xs:\n    s += x\n") == [(3, "s")]
    assert string_concat_in_loops("n = 0\nfor x in xs:\n    n += 1\n") == []


def test_plain_self_assignment_form():
    assert check("""
    s = "a"
    while cond:
        s = s + "b"
    """) == [(3, "s")]


def test_invalid_source_and_non_str():
    with pytest.raises(SyntaxError):
        string_concat_in_loops("for")
    with pytest.raises(TypeError):
        string_concat_in_loops(None)


def test_fstring_and_str_call_initializers():
    assert check("""
    a = f"{1}"
    b = str(2)
    for _ in r:
        a += "x"
        b += "y"
    """) == [(4, "a"), (5, "b")]


def test_rebound_to_non_string_inside_loop_stops_reporting():
    assert check("""
    s = ""
    for x in xs:
        s = 0
        s += x
    """) == []


def test_concatenation_outside_loops_is_not_reported():
    assert check("""
    s = ""
    s += "a"
    s = s + "b"
    """) == []


def test_function_scope_is_independent_of_module_scope():
    assert check("""
    s = ""
    def f():
        s = 0
        for x in xs:
            s += x
    def g():
        t = "start"
        for x in xs:
            t += x
    """) == [(9, "t")]


def test_nested_function_inside_loop_is_not_scanned():
    assert check("""
    s = ""
    for x in xs:
        def inner():
            s = ""
            s += "a"
        s += "b"
    """) == [(6, "s")]


def test_nested_blocks_inside_loop_are_scanned():
    assert check("""
    s = ""
    for x in xs:
        if x:
            try:
                s += x
            except ValueError:
                s = s + "!"
        else:
            with lock:
                s += "z"
    """) == [(5, "s"), (7, "s"), (10, "s")]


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


def test_string_rebinding_inside_loop_resumes_reporting():
    assert check("""
    s = ""
    for x in xs:
        s = 0
        s += 1
        s = "again"
        s += x
    """) == [(6, "s")]


def test_empty_module_and_sorted_output():
    assert string_concat_in_loops("") == []
    assert check("""
    b = ""
    a = ""
    while True:
        b += "1"
        a += "2"
    """) == [(4, "b"), (5, "a")]


def test_annotated_initializers_and_tuple_loop_targets():
    assert check("""
    s: str = ""
    n: int = 0
    t: str
    for a, b in pairs:
        s += a
        n += 1
    for s, x in pairs:
        s += x
    """) == [(5, "s")]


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


def test_statements_after_a_loop_are_still_analyzed():
    source = (
        "a = 'x'\n"
        "b = 'y'\n"
        "for i in range(2):\n"
        "    a += 'z'\n"
        "while False:\n"
        "    b += 'w'\n"
        "c = ''\n"
        "for j in range(2):\n"
        "    c = c + 'q'\n"
    )
    assert string_concat_in_loops(source) == [(4, "a"), (6, "b"), (9, "c")]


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


def test_try_blocks_are_walked_in_source_order():
    assert check("""
    s = ""
    for x in xs:
        try:
            s += "a"
        except ValueError:
            s = 0
        else:
            s += "b"
        finally:
            s += "c"
    """) == [(4, "s")]


def test_tuple_assignment_inside_a_loop_does_not_stop_the_scan():
    source = (
        "s = 'a'\n"
        "for i in range(2):\n"
        "    a, b = 1, 2\n"
        "    s += 'x'\n"
    )
    assert string_concat_in_loops(source) == [(4, "s")]


def test_chained_assignment_with_a_tuple_target_still_tracks_the_name_target():
    source = (
        "for i in range(2):\n"
        "    a, b = c = 'xy'\n"
        "    c += 'z'\n"
    )
    assert string_concat_in_loops(source) == [(3, "c")]
