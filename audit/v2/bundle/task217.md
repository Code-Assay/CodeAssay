# task217: Shadowed Builtin Detector

## Description

shadowed_builtins(source: str) -> list[tuple[int, str, str]] parses a string of Python source with the ast module and returns a tuple (line, name, kind) for every place where a name that is a builtin is bound, where line is the 1-based line on which the bound name itself appears (so in a multiline unpacking target or a multiline import each name reports its own line) and a name is a builtin when it is an attribute of the builtins module (name in dir(builtins)). Names starting with an underscore never count. Every binding occurrence is reported separately, so a name bound twice gives two tuples. kind is one of: 'assign' for a plain name that is a target of =, of an annotated assignment (with or without a value), of an augmented assignment, of the walrus operator, or of the as clause of a with item or an except handler, including names inside tuple, list, and starred unpacking targets; 'param' for every parameter of a def, async def, or lambda, including positional-only, keyword-only, *args, and **kwargs names; 'def' for the name of a def or async def; 'class' for the name of a class; 'import' for the name that an import statement binds, which is the alias when as is used, the first dotted component for import a.b, and the imported name for from m import x (from m import * binds nothing); 'for' for every plain name in the target of a for or async for statement or of a comprehension. Attribute targets such as self.list = 1 and subscript targets such as d['list'] = 1 do not count, and del, global, and nonlocal statements bind nothing. Code inside functions, classes, and nested blocks is inspected in the same way. The result is sorted by (line, name, kind). has_shadowing(source: str) -> bool returns True when the list is not empty. Invalid source raises SyntaxError (the exception from ast.parse propagates). Example: shadowed_builtins('import json as list\ndef id(input, _len):\n    self.max = 3\n    for str in input:\n        sum = 0\n    return sum\n') -> [(1, 'list', 'import'), (2, 'id', 'def'), (2, 'input', 'param'), (4, 'str', 'for'), (5, 'sum', 'assign')] because _len starts with an underscore and self.max is an attribute target.

## Reference solution (src/solution.py)

```python
from __future__ import annotations

import ast
import builtins

_BUILTINS = frozenset(dir(builtins))
_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)


def _names(target: ast.AST) -> list[tuple[int, str]]:
    """(line, name) pairs bound by an assignment or loop target; attributes and subscripts give nothing."""
    if isinstance(target, ast.Name):
        return [(target.lineno, target.id)]
    if isinstance(target, ast.Starred):
        return _names(target.value)
    if isinstance(target, (ast.Tuple, ast.List)):
        return [pair for elt in target.elts for pair in _names(elt)]
    return []


def _bindings(node: ast.AST) -> list[tuple[int, str, str]]:
    line = getattr(node, "lineno", 0)
    if isinstance(node, ast.Assign):
        return [(ln, n, "assign") for t in node.targets for ln, n in _names(t)]
    if isinstance(node, (ast.AnnAssign, ast.AugAssign, ast.NamedExpr)):
        return [(ln, n, "assign") for ln, n in _names(node.target)]
    if isinstance(node, ast.withitem) and node.optional_vars is not None:
        return [(ln, n, "assign") for ln, n in _names(node.optional_vars)]
    if isinstance(node, ast.ExceptHandler) and node.name:
        return [(line, node.name, "assign")]
    if isinstance(node, ast.arg):
        return [(line, node.arg, "param")]
    if isinstance(node, _FUNCS):
        return [(line, node.name, "def")]
    if isinstance(node, ast.ClassDef):
        return [(line, node.name, "class")]
    if isinstance(node, (ast.Import, ast.ImportFrom)):
        out = []
        for alias in node.names:
            if alias.name != "*":
                alias_line = getattr(alias, "lineno", line)
                out.append((alias_line, alias.asname or alias.name.split(".")[0], "import"))
        return out
    if isinstance(node, (ast.For, ast.AsyncFor, ast.comprehension)):
        return [(ln, n, "for") for ln, n in _names(node.target)]
    return []


def shadowed_builtins(source: str) -> list[tuple[int, str, str]]:
    tree = ast.parse(source)
    found = [
        entry
        for node in ast.walk(tree)
        for entry in _bindings(node)
        if entry[1] in _BUILTINS and not entry[1].startswith("_")
    ]
    return sorted(found)


def has_shadowing(source: str) -> bool:
    return bool(shadowed_builtins(source))
```

## Full test suite (tests/test_solution.py)

```python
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


def test_plain_assignment_and_has_shadowing():
    assert shadowed_builtins("list = [1]\nx = 2\n") == [(1, "list", "assign")]
    assert has_shadowing("list = [1]\n") is True
    assert has_shadowing("items = [1]\n") is False


def test_empty_module():
    assert shadowed_builtins("") == []
    assert has_shadowing("") is False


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


def test_underscore_names_never_count():
    src = "_ = 1\n__import__ = 2\n__name__ = 'x'\ndef _(input):\n    pass\n"
    assert shadowed_builtins(src) == [(4, "input", "param")]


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


def test_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        shadowed_builtins("list = (\n")


def test_has_shadowing_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        has_shadowing("def f():\nlist = 1\n")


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


def test_sorted_by_line_then_name_then_kind():
    src = "def id(id):\n    pass\nzip = 1; list = 2\nmax = 3\n"
    assert shadowed_builtins(src) == [
        (1, "id", "def"),
        (1, "id", "param"),
        (3, "list", "assign"),
        (3, "zip", "assign"),
        (4, "max", "assign"),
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
```
