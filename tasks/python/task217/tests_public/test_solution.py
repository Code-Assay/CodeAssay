from textwrap import dedent

import pytest

from src.solution import has_shadowing, shadowed_builtins


def test_plain_assignment_and_has_shadowing():
    assert shadowed_builtins("list = [1]\nx = 2\n") == [(1, "list", "assign")]
    assert has_shadowing("list = [1]\n") is True
    assert has_shadowing("items = [1]\n") is False


def test_all_parameter_kinds_and_lambda():
    src = "def f(min, /, max, *iter, sum, **dict):\n    pass\ng = lambda len, *, id: len\n"
    assert shadowed_builtins(src) == [
        (1, "dict", "param"),
        (1, "iter", "param"),
        (1, "max", "param"),
        (1, "min", "param"),
        (1, "sum", "param"),
        (3, "id", "param"),
        (3, "len", "param"),
    ]


def test_underscore_names_never_count():
    src = "_ = 1\n__import__ = 2\n__name__ = 'x'\ndef _(input):\n    pass\n"
    assert shadowed_builtins(src) == [(4, "input", "param")]


def test_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        shadowed_builtins("list = (\n")


def test_def_class_and_method_kinds_at_any_depth():
    src = dedent(
        """
        class dict:
            def len(self):
                async def id():
                    class set:
                        pass
        """
    )
    assert shadowed_builtins(src) == [
        (2, "dict", "class"),
        (3, "len", "def"),
        (4, "id", "def"),
        (5, "set", "class"),
    ]


def test_other_binding_forms():
    src = dedent(
        """
        [x for len in xs]
        {x: y for id, x in xs}
        async def f(fh):
            async for max in fh:
                pass
            with open(fh) as open, fh as (min, sum):
                pass
            try:
                pass
            except ValueError as type:
                pass
            if (dir := 1):
                pass
            input += 1
            str: int
            bytes: int = 1
        """
    )
    assert shadowed_builtins(src) == [
        (2, "len", "for"),
        (3, "id", "for"),
        (5, "max", "for"),
        (7, "min", "assign"),
        (7, "open", "assign"),
        (7, "sum", "assign"),
        (11, "type", "assign"),
        (13, "dir", "assign"),
        (15, "input", "assign"),
        (16, "str", "assign"),
        (17, "bytes", "assign"),
    ]


def test_multiline_targets_report_each_name_on_its_own_line():
    src = dedent(
        """
        list, (
            sum, id) = 1, (2, 3)
        for (max,
             min) in xs:
            pass
        from m import (
            filter,
            zip,
        )
        with open(f) as (
            dir,
            type):
            pass
        """
    )
    assert shadowed_builtins(src) == [
        (2, "list", "assign"),
        (3, "id", "assign"),
        (3, "sum", "assign"),
        (4, "max", "for"),
        (5, "min", "for"),
        (8, "filter", "import"),
        (9, "zip", "import"),
        (12, "dir", "assign"),
        (13, "type", "assign"),
    ]
