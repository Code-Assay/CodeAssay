# task213: Nesting Depth Analyzer

## Description

max_nesting(source: str) -> dict[str, int] parses a string of Python source with the ast module and returns a dict that maps the name of every function defined directly in the module body (def or async def; methods inside classes are not reported) to the maximum block nesting depth found in that function, with keys in the order of the def lines. The depth of a simple statement placed directly in the function body is 0. The bodies of if, for, async for, while, with, async with, try, and match statements add one level: every statement inside the body, the else part, an except handler, the finally part, or a case body of such a statement is one level deeper than the statement itself. An if statement that is the only statement in the else part of another if (which is how elif is represented in the ast) stays at the level of that outer if, so an elif chain does not add levels. A nested def, async def, or class statement does not add a level: the statements inside it are at the same level as the def or class statement itself, and their blocks count toward the enclosing top-level function. A function whose body contains no block statements has depth 0. functions_over(source: str, limit: int) -> list[str] returns the names of the top-level functions whose depth is strictly greater than limit, sorted alphabetically. Invalid source raises SyntaxError (the exception from ast.parse propagates). Example: max_nesting('def f(x):\n    if x:\n        for i in x:\n            pass\n    elif x is None:\n        return 1\n    return 0\n\ndef g():\n    return 1\n') -> {'f': 2, 'g': 0} because the for statement sits inside the if body (depth 1) and its own body pass is at depth 2, while the elif branch is at depth 1; functions_over with the same source and limit 1 returns ['f'].

## Reference solution (src/solution.py)

```python
from __future__ import annotations

import ast

_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)
_LOOPS = (ast.For, ast.AsyncFor, ast.While)
_TRIES = (ast.Try,) + ((ast.TryStar,) if hasattr(ast, "TryStar") else ())


def _block(stmts: list[ast.stmt], level: int) -> int:
    """Deepest level reached by the statements of a block placed at `level`."""
    return max((_stmt(s, level) for s in stmts), default=0)


def _stmt(node: ast.stmt, level: int) -> int:
    inner = level + 1
    if isinstance(node, ast.If):
        depth = _block(node.body, inner)
        orelse = node.orelse
        if len(orelse) == 1 and isinstance(orelse[0], ast.If):
            depth = max(depth, _stmt(orelse[0], level))
        else:
            depth = max(depth, _block(orelse, inner))
        return depth
    if isinstance(node, _LOOPS):
        return max(_block(node.body, inner), _block(node.orelse, inner))
    if isinstance(node, (ast.With, ast.AsyncWith)):
        return _block(node.body, inner)
    if isinstance(node, _TRIES):
        parts = [node.body, node.orelse, node.finalbody]
        parts.extend(handler.body for handler in node.handlers)
        return max(_block(part, inner) for part in parts)
    if isinstance(node, ast.Match):
        return max(_block(case.body, inner) for case in node.cases)
    if isinstance(node, _FUNCS + (ast.ClassDef,)):
        return max(level, _block(node.body, level))
    return level


def max_nesting(source: str) -> dict[str, int]:
    tree = ast.parse(source)
    result: dict[str, int] = {}
    for node in tree.body:
        if isinstance(node, _FUNCS):
            result[node.name] = _block(node.body, 0)
    return result


def functions_over(source: str, limit: int) -> list[str]:
    depths = max_nesting(source)
    return sorted(name for name, depth in depths.items() if depth > limit)
```

## Full test suite (tests/test_solution.py)

```python
from textwrap import dedent

import pytest

from src.solution import functions_over, max_nesting


def test_example_from_description():
    src = (
        "def f(x):\n    if x:\n        for i in x:\n            pass\n"
        "    elif x is None:\n        return 1\n    return 0\n\n"
        "def g():\n    return 1\n"
    )
    assert max_nesting(src) == {"f": 2, "g": 0}
    assert functions_over(src, 1) == ["f"]


def test_while_inside_with_is_depth_two():
    src = dedent(
        """
        def f(fh):
            with fh:
                while True:
                    break
            return 1
        """
    )
    assert max_nesting(src) == {"f": 2}
    assert functions_over(src, 1) == ["f"]
    assert functions_over(src, 2) == []


def test_empty_module():
    assert max_nesting("") == {}
    assert functions_over("", 0) == []


def test_elif_chain_does_not_add_levels():
    src = dedent(
        """
        def f(x):
            if x == 1:
                pass
            elif x == 2:
                pass
            elif x == 3:
                if x:
                    pass
            else:
                pass
        """
    )
    assert max_nesting(src) == {"f": 2}
    plain = "def f(x):\n    if x:\n        pass\n    elif x is None:\n        pass\n"
    assert max_nesting(plain) == {"f": 1}


def test_try_parts_each_add_one_level():
    src = dedent(
        """
        def f():
            try:
                pass
            except ValueError:
                if True:
                    pass
            else:
                pass
            finally:
                pass
        """
    )
    assert max_nesting(src) == {"f": 2}


def test_nested_function_blocks_count_for_parent_without_extra_level():
    src = dedent(
        """
        def outer():
            def inner():
                for i in range(3):
                    if i:
                        pass
            return inner
        """
    )
    assert max_nesting(src) == {"outer": 2}
    assert "inner" not in max_nesting(src)


def test_methods_not_reported_but_nested_class_counts_for_parent():
    src = dedent(
        """
        class C:
            def m(self):
                if self:
                    pass

        def f():
            class Local:
                def m(self):
                    while True:
                        pass
            return Local
        """
    )
    assert max_nesting(src) == {"f": 1}


def test_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        max_nesting("def f(:\n")


def test_functions_over_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        functions_over("def f():\nreturn 1\n", 0)


def test_functions_over_limit_boundaries():
    src = "def f(x):\n    if x:\n        if x:\n            pass\n"
    assert max_nesting(src) == {"f": 2}
    assert functions_over(src, 1) == ["f"]
    assert functions_over(src, 2) == []
    assert functions_over(src, 3) == []


def test_match_case_bodies_add_one_level():
    src = dedent(
        """
        def f(x):
            match x:
                case 1:
                    pass
                case _:
                    for i in x:
                        pass
        """
    )
    assert max_nesting(src) == {"f": 2}


def test_functions_over_sorted_alphabetically_not_by_line():
    src = dedent(
        """
        def zeta():
            if True:
                pass

        def alpha():
            while True:
                pass

        def mid():
            return 0
        """
    )
    assert functions_over(src, 0) == ["alpha", "zeta"]
    assert list(max_nesting(src)) == ["zeta", "alpha", "mid"]


def test_loop_else_and_async_blocks_add_levels():
    src = dedent(
        """
        async def f(xs):
            for x in xs:
                pass
            else:
                async with xs:
                    async for y in xs:
                        pass
        """
    )
    assert max_nesting(src) == {"f": 3}


def test_function_without_blocks_has_depth_zero():
    src = "def f(x):\n    y = x + 1\n    z = [i for i in y if i]\n    return z\n"
    assert max_nesting(src) == {"f": 0}
    assert functions_over(src, 0) == []
```
