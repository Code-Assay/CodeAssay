import textwrap

import pytest

from src.solution import boolean_parameters, boolean_traps


def test_keyword_bool_arguments_are_fine():
    assert boolean_traps("f(flag=True, other=False)\n") == []


def test_allow_list_skips_named_callees():
    src = "log(True)\nobj.set(False)\n"
    assert boolean_traps(src, allow=frozenset({"log"})) == [(2, "obj.set", 0)]
    assert boolean_traps(src, allow=frozenset({"log", "obj.set"})) == []


def test_non_bool_constants_are_not_traps():
    assert boolean_traps("f(1, 0, None, 'True')\n") == []


def test_parameters_in_methods_and_nested_functions():
    src = textwrap.dedent("""
    class C:
        def m(self, x, fast=True):
            def helper(y=False, /):
                pass
    """)
    assert boolean_parameters(src) == [(3, "C.m", "fast"), (4, "C.m.helper", "y")]


def test_calls_inside_nested_scopes_are_scanned():
    src = textwrap.dedent("""
    def f():
        class K:
            def m(self):
                return toggle(True)
    """)
    assert boolean_traps(src) == [(5, "toggle", 0)]


def test_sorting_by_line_then_position():
    src = "b(True, True)\na(False)\n"
    assert boolean_traps(src) == [(1, "b", 0), (1, "b", 1), (2, "a", 0)]


def test_parameters_of_definitions_inside_control_flow_blocks():
    src = (
        "if True:\n"
        "    def f(flag=False):\n"
        "        pass\n"
        "class C:\n"
        "    try:\n"
        "        def m(self, on=True):\n"
        "            pass\n"
        "    except Exception:\n"
        "        pass\n"
    )
    assert boolean_parameters(src) == [(2, "f", "flag"), (6, "C.m", "on")]
