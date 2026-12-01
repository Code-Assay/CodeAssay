import textwrap

import pytest

from src.solution import cognitive_complexity, functions_over


def cc(text):
    return cognitive_complexity(textwrap.dedent(text).lstrip("\n"))


def test_straight_line_function_scores_zero():
    assert cc("def f(x):\n    y = x + 1\n    return y\n") == {"f": 0}


def test_elif_and_else_do_not_add_nesting():
    assert cc("""
    def f(a):
        if a == 1:
            return 1
        elif a == 2:
            return 2
        else:
            return 3
    """) == {"f": 3}


def test_try_except_and_with():
    assert cc("""
    def f():
        try:
            g()
        except ValueError:
            pass
        except KeyError:
            if x:
                pass
        with lock:
            if y:
                pass
    """) == {"f": 1 + 1 + 1 + 2 + 2}


def test_methods_are_qualified_and_nested_classes_ignored_at_top_level():
    assert cc("""
    class A:
        def m(self, x):
            while x:
                x -= 1
        class Inner:
            def deep(self):
                if True:
                    pass
    """) == {"A.m": 1}


def test_loop_else_and_while_nesting():
    assert cc("""
    def f(xs):
        for x in xs:
            while x:
                x -= 1
        else:
            return 0
    """) == {"f": 1 + 2}


def test_empty_module_and_async_function():
    assert cognitive_complexity("") == {}
    assert cc("""
    async def f(xs):
        async for x in xs:
            if x:
                pass
    """) == {"f": 3}


def test_parenthesized_and_nested_boolean_runs():
    assert cc("def f(a, b, c):\n    return (a and b) and c\n") == {"f": 1}
    assert cc("def f(a, b, c, d):\n    return a and (b or c) and d\n") == {"f": 3}
    assert cc("def f(a, b, c):\n    return a and (b and c)\n") == {"f": 1}
    assert cc("def f(a, b, c):\n    return a and not (b or c)\n") == {"f": 2}
