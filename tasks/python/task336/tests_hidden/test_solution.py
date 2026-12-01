import textwrap

import pytest

from src.solution import string_concat_in_loops


def check(text):
    return string_concat_in_loops(textwrap.dedent(text).lstrip("\n"))


def test_worked_examples():
    assert string_concat_in_loops("s = ''\nfor x in xs:\n    s += x\n") == [(3, "s")]
    assert string_concat_in_loops("n = 0\nfor x in xs:\n    n += 1\n") == []


def test_invalid_source_and_non_str():
    with pytest.raises(SyntaxError):
        string_concat_in_loops("for")
    with pytest.raises(TypeError):
        string_concat_in_loops(None)


def test_rebound_to_non_string_inside_loop_stops_reporting():
    assert check("""
    s = ""
    for x in xs:
        s = 0
        s += x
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


def test_string_rebinding_inside_loop_resumes_reporting():
    assert check("""
    s = ""
    for x in xs:
        s = 0
        s += 1
        s = "again"
        s += x
    """) == [(6, "s")]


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


def test_chained_assignment_with_a_tuple_target_still_tracks_the_name_target():
    source = (
        "for i in range(2):\n"
        "    a, b = c = 'xy'\n"
        "    c += 'z'\n"
    )
    assert string_concat_in_loops(source) == [(3, "c")]
