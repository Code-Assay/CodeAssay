import textwrap

import pytest

from src.solution import boolean_parameters, boolean_traps


def test_worked_examples():
    src = "x = 1\ny = 2\nset_visible(True)\nw.draw(1, False, flag=True)\n"
    assert boolean_traps(src) == [(3, "set_visible", 0), (4, "w.draw", 1)]
    assert boolean_parameters("def f(a, verbose=False, *, strict=True):\n    pass\n") == [(1, "f", "verbose")]


def test_keyword_bool_arguments_are_fine():
    assert boolean_traps("f(flag=True, other=False)\n") == []


def test_invalid_source_and_non_str():
    with pytest.raises(SyntaxError):
        boolean_traps("f(")
    with pytest.raises(TypeError):
        boolean_parameters(123)


def test_allow_list_skips_named_callees():
    src = "log(True)\nobj.set(False)\n"
    assert boolean_traps(src, allow=frozenset({"log"})) == [(2, "obj.set", 0)]
    assert boolean_traps(src, allow=frozenset({"log", "obj.set"})) == []


def test_dotted_chain_and_expression_callee():
    src = "a.b.c(True)\nfuncs[0](False)\n(lambda x: x)(True)\n"
    assert boolean_traps(src) == [(1, "a.b.c", 0), (2, "<expr>", 0), (3, "<expr>", 0)]


def test_non_bool_constants_are_not_traps():
    assert boolean_traps("f(1, 0, None, 'True')\n") == []


def test_nested_calls_and_multiple_positions():
    src = "outer(inner(True), False, True)\n"
    assert boolean_traps(src) == [(1, "inner", 0), (1, "outer", 1), (1, "outer", 2)]


def test_parameters_in_methods_and_nested_functions():
    src = textwrap.dedent("""
    class C:
        def m(self, x, fast=True):
            def helper(y=False, /):
                pass
    """)
    assert boolean_parameters(src) == [(3, "C.m", "fast"), (4, "C.m.helper", "y")]


def test_keyword_only_bool_defaults_are_not_reported():
    assert boolean_parameters("def f(*, a=True, b=False):\n    pass\n") == []
    assert boolean_parameters("def g(a=1, b=None):\n    pass\n") == []


def test_calls_inside_nested_scopes_are_scanned():
    src = textwrap.dedent("""
    def f():
        class K:
            def m(self):
                return toggle(True)
    """)
    assert boolean_traps(src) == [(5, "toggle", 0)]


def test_empty_module():
    assert boolean_traps("") == []
    assert boolean_parameters("") == []


def test_sorting_by_line_then_position():
    src = "b(True, True)\na(False)\n"
    assert boolean_traps(src) == [(1, "b", 0), (1, "b", 1), (2, "a", 0)]


def test_traps_on_one_line_are_ordered_by_callee_and_parameters_by_line():
    source = "x = g(True) or f(True)\n"
    assert boolean_traps(source) == [(1, "f", 0), (1, "g", 0)]
    source = (
        "def zeta(a, flag=True):\n"
        "    pass\n"
        "def alpha(b, flag=False):\n"
        "    pass\n"
    )
    assert boolean_parameters(source) == [(1, "zeta", "flag"), (3, "alpha", "flag")]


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


def test_same_line_and_position_traps_are_ordered_by_callee():
    assert boolean_traps("b(True); a(True); c.d(True)\n") == [(1, "a", 0), (1, "b", 0), (1, "c.d", 0)]
