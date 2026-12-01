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


def test_empty_module_and_empty_function():
    assert unused_locals("") == {}
    assert unused_locals("def f():\n    pass\n") == {}


def test_augmented_assignment_counts_as_read():
    assert unused_locals("def f():\n    x = 0\n    x += 1\n") == {}
    assert unused_locals("def f():\n    x += 1\n") == {}
    assert unused_locals("def f():\n    x: int = 0\n    y: int\n") == {"f": ["x"]}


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


def test_indentation_error_raises_syntax_error():
    with pytest.raises(SyntaxError):
        unused_locals("def f():\nx = 1\n")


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
