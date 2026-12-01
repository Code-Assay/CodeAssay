from textwrap import dedent

import pytest

from src.solution import has_shadowing, shadowed_builtins


def test_example_from_description():
    src = (
        "import json as list\ndef id(input, _len):\n    self.max = 3\n"
        "    for str in input:\n        sum = 0\n    return sum\n"
    )
    assert shadowed_builtins(src) == [
        (1, "list", "import"),
        (2, "id", "def"),
        (2, "input", "param"),
        (4, "str", "for"),
        (5, "sum", "assign"),
    ]


def test_empty_module():
    assert shadowed_builtins("") == []
    assert has_shadowing("") is False


def test_attribute_and_subscript_targets_ignored_but_unpacking_counts():
    src = dedent(
        """
        self.list = 1
        d["dict"] = 2
        obj.attr.max = 3
        min, (max, *rest) = 1, (2, 3)
        [sum, id] = 4, 5
        """
    )
    assert shadowed_builtins(src) == [
        (5, "max", "assign"),
        (5, "min", "assign"),
        (6, "id", "assign"),
        (6, "sum", "assign"),
    ]


def test_import_forms():
    src = dedent(
        """
        import os
        import input
        import list.sub
        import os.path as map
        from x import filter
        from x import range as zip
        from x import *
        """
    )
    assert shadowed_builtins(src) == [
        (3, "input", "import"),
        (4, "list", "import"),
        (5, "map", "import"),
        (6, "filter", "import"),
        (7, "zip", "import"),
    ]


def test_has_shadowing_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        has_shadowing("def f():\nlist = 1\n")


def test_sorted_by_line_then_name_then_kind():
    src = "def id(id):\n    pass\nzip = 1; list = 2\nmax = 3\n"
    assert shadowed_builtins(src) == [
        (1, "id", "def"),
        (1, "id", "param"),
        (3, "list", "assign"),
        (3, "zip", "assign"),
        (4, "max", "assign"),
    ]


def test_non_binding_statements_and_non_builtin_names_ignored():
    src = dedent(
        """
        def f():
            global list
            nonlocal max
            del sum
            print(len)
            listing = 1
            items = 2
        """
    )
    assert shadowed_builtins(src) == []
    assert has_shadowing(src) is False
