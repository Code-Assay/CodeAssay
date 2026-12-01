from textwrap import dedent

import pytest

from src.solution import unused_locals


def test_single_function_with_one_unused_local():
    assert unused_locals("def f():\n    x = 1\n    y = 2\n    return x\n") == {"f": ["y"]}
    assert unused_locals("def f():\n    x = 1\n    return x\n") == {}


def test_underscore_global_nonlocal_and_parameters_ignored():
    src = dedent(
        """
        def f(a, b=1, *args, **kw):
            _tmp = 1
            __x = 2
            global counter
            counter = 3
            a = 4
            def g():
                nonlocal a
                a = 5
                h = 6
            return g
        """
    )
    assert unused_locals(src) == {"f.g": ["h"]}


def test_loop_targets():
    src = dedent(
        """
        def f(xs):
            for i in xs:
                print(i)
            for j in xs:
                pass
            for k, (m, n) in xs:
                print(k, n)
            async for q in xs:
                pass
        """
    )
    assert unused_locals(src) == {"f": ["j", "m", "q"]}


def test_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        unused_locals("def f(:\n    x = 1\n")


def test_comprehension_and_lambda_bindings_are_not_locals():
    src = dedent(
        """
        def f(xs):
            limit = 3
            a = [i for i in xs if i < limit]
            b = {k: v for k, v in xs}
            c = lambda p: p
            return a, b, c

        def g(xs):
            unused = 1
            return [j for j in xs]
        """
    )
    assert unused_locals(src) == {"g": ["unused"]}


def test_names_sorted_and_keys_in_def_order_with_nested_classes():
    src = dedent(
        """
        def zeta():
            b = 1
            a = 2

        class Outer:
            class Inner:
                def m(self):
                    q = 1

        def alpha():
            c = 3
        """
    )
    result = unused_locals(src)
    assert result == {"zeta": ["a", "b"], "Outer.Inner.m": ["q"], "alpha": ["c"]}
    assert list(result) == ["zeta", "Outer.Inner.m", "alpha"]


def test_augmented_assignment_in_nested_scope_counts_as_read_of_outer_local():
    src = dedent(
        """
        def outer():
            x = 0
            y = 0
            def inner():
                nonlocal x
                x += 1
            return inner
        """
    )
    assert unused_locals(src) == {"outer": ["y"]}
