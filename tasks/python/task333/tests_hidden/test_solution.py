import textwrap

import pytest

from src.solution import boolean_parameters, boolean_traps


def test_worked_examples():
    src = "x = 1\ny = 2\nset_visible(True)\nw.draw(1, False, flag=True)\n"
    assert boolean_traps(src) == [(3, "set_visible", 0), (4, "w.draw", 1)]
    assert boolean_parameters("def f(a, verbose=False, *, strict=True):\n    pass\n") == [(1, "f", "verbose")]


def test_invalid_source_and_non_str():
    with pytest.raises(SyntaxError):
        boolean_traps("f(")
    with pytest.raises(TypeError):
        boolean_parameters(123)


def test_dotted_chain_and_expression_callee():
    src = "a.b.c(True)\nfuncs[0](False)\n(lambda x: x)(True)\n"
    assert boolean_traps(src) == [(1, "a.b.c", 0), (2, "<expr>", 0), (3, "<expr>", 0)]


def test_nested_calls_and_multiple_positions():
    src = "outer(inner(True), False, True)\n"
    assert boolean_traps(src) == [(1, "inner", 0), (1, "outer", 1), (1, "outer", 2)]


def test_keyword_only_bool_defaults_are_not_reported():
    assert boolean_parameters("def f(*, a=True, b=False):\n    pass\n") == []
    assert boolean_parameters("def g(a=1, b=None):\n    pass\n") == []


def test_empty_module():
    assert boolean_traps("") == []
    assert boolean_parameters("") == []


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


def test_same_line_and_position_traps_are_ordered_by_callee():
    assert boolean_traps("b(True); a(True); c.d(True)\n") == [(1, "a", 0), (1, "b", 0), (1, "c.d", 0)]
