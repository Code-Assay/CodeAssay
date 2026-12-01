import textwrap

import pytest

from src.solution import cognitive_complexity, functions_over


def cc(text):
    return cognitive_complexity(textwrap.dedent(text).lstrip("\n"))


def test_worked_examples():
    assert cc("""
    def f(a, b):
        if a:
            for x in b:
                if x:
                    return 1
    """) == {"f": 6}
    assert cc("def g(a, b, c):\n    return a and b or c\n") == {"g": 2}


def test_straight_line_function_scores_zero():
    assert cc("def f(x):\n    y = x + 1\n    return y\n") == {"f": 0}


def test_invalid_source_and_limit():
    with pytest.raises(SyntaxError):
        cognitive_complexity("def f(:")
    with pytest.raises(TypeError):
        cognitive_complexity(None)
    with pytest.raises(ValueError):
        functions_over("def f(): pass", -1)
    with pytest.raises(ValueError):
        functions_over("def f(): pass", True)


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


def test_boolean_operator_runs():
    assert cc("def f(a, b, c, d):\n    return a and b and c and d\n") == {"f": 1}
    assert cc("def f(a, b, c, d):\n    return (a and b) or (c and d)\n") == {"f": 3}
    assert cc("def f(a, b):\n    return not a or b\n") == {"f": 1}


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


def test_nested_function_and_recursion():
    assert cc("""
    def f(n):
        def helper():
            if n:
                return f(n - 1)
        return helper()
    """) == {"f": 1 + 2 + 1}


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


def test_functions_over_sorted():
    src = "def b():\n    if x:\n        pass\ndef a():\n    if x:\n        if y:\n            pass\ndef c():\n    pass\n"
    assert functions_over(src, 0) == ["a", "b"]
    assert functions_over(src, 1) == ["a"]
    assert functions_over(src, 3) == []


def test_loop_else_and_while_nesting():
    assert cc("""
    def f(xs):
        for x in xs:
            while x:
                x -= 1
        else:
            return 0
    """) == {"f": 1 + 2}


def test_boolean_ops_inside_conditions_count_with_the_statement():
    assert cc("""
    def f(a, b):
        if a and b:
            return 1
        return a or b
    """) == {"f": 3}


def test_empty_module_and_async_function():
    assert cognitive_complexity("") == {}
    assert cc("""
    async def f(xs):
        async for x in xs:
            if x:
                pass
    """) == {"f": 3}


def test_nested_blocks_in_every_kind_of_branch_are_scored():
    source = "\n".join([
        "def f(a, b, c):",
        "    if a:",
        "        pass",
        "    elif b and f(0):",
        "        if a:",
        "            pass",
        "    else:",
        "        while a:",
        "            try:",
        "                pass",
        "            except KeyError:",
        "                pass",
        "    for x in b:",
        "        pass",
        "    else:",
        "        if c:",
        "            pass",
        "    try:",
        "        if a:",
        "            pass",
        "    except ValueError:",
        "        if b:",
        "            pass",
        "    else:",
        "        if c:",
        "            pass",
        "    finally:",
        "        if a:",
        "            pass",
        "    def inner():",
        "        if a:",
        "            pass",
        "    if a:",
        "        @deco(b or c)",
        "        def inner2():",
        "            pass",
        "    return f(1) + f(2)",
    ]) + "\n"
    # if 1, elif 1+1+1 (bool op and own call), nested if 2, else 1, while 2,
    # try at level 2 is 3 plus 1 for its handler, for 1, for-else if 2,
    # try 1, try-body if 2, except 1, except if 2, try-else if 2, finally if 2,
    # inner 1, inner if 2, if 1, decorator bool 1, inner2 2, two recursive calls 2
    assert cognitive_complexity(source) == {"f": 35}


def test_parenthesized_and_nested_boolean_runs():
    assert cc("def f(a, b, c):\n    return (a and b) and c\n") == {"f": 1}
    assert cc("def f(a, b, c, d):\n    return a and (b or c) and d\n") == {"f": 3}
    assert cc("def f(a, b, c):\n    return a and (b and c)\n") == {"f": 1}
    assert cc("def f(a, b, c):\n    return a and not (b or c)\n") == {"f": 2}
