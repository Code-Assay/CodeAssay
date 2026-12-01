from textwrap import dedent

import pytest

from src.solution import unused_locals


def test_example_from_description():
    src = (
        "class C:\n    def m(self, xs):\n        total = 0\n        unused = 5\n"
        "        for i in xs:\n            total += 1\n        return total\n\n"
        "def f():\n    a = 1\n    b = 2\n    return a\n"
    )
    assert unused_locals(src) == {"C.m": ["i", "unused"], "f": ["b"]}


def test_single_function_with_one_unused_local():
    assert unused_locals("def f():\n    x = 1\n    y = 2\n    return x\n") == {"f": ["y"]}
    assert unused_locals("def f():\n    x = 1\n    return x\n") == {}


def test_empty_module_and_empty_function():
    assert unused_locals("") == {}
    assert unused_locals("def f():\n    pass\n") == {}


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


def test_augmented_assignment_counts_as_read():
    assert unused_locals("def f():\n    x = 0\n    x += 1\n") == {}
    assert unused_locals("def f():\n    x += 1\n") == {}
    assert unused_locals("def f():\n    x: int = 0\n    y: int\n") == {"f": ["x"]}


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


def test_reads_in_nested_scopes_count_and_nested_functions_reported_separately():
    src = dedent(
        """
        def outer():
            x = 1
            y = 2
            z = 3
            def inner():
                w = 4
                return x
            f = lambda: y
            class K:
                attr = z
            return inner, f, K
        """
    )
    assert unused_locals(src) == {"outer.inner": ["w"]}


def test_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        unused_locals("def f(:\n    x = 1\n")


def test_indentation_error_raises_syntax_error():
    with pytest.raises(SyntaxError):
        unused_locals("def f():\nx = 1\n")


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


def test_with_walrus_except_and_unpacking_targets():
    src = dedent(
        """
        def f(path, items):
            with open(path) as fh, open(path) as other:
                data = fh.read()
            try:
                pass
            except ValueError as err:
                pass
            if (n := len(items)) > 1:
                pass
            first, *rest = items
            return data, first
        """
    )
    assert unused_locals(src) == {"f": ["err", "n", "other", "rest"]}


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


def test_read_before_write_counts_and_attribute_targets_are_not_locals():
    src = dedent(
        """
        def f(self):
            print(x)
            x = 1
            self.y = 2
            d["k"] = 3
            z = 4
        """
    )
    assert unused_locals(src) == {"f": ["z"]}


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
