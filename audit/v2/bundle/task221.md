# task221: Coverage Gap Reporter

## Description

coverage_gaps(source: str, executed_lines: set[int], threshold: float = 0.8) -> list[dict] parses a string of Python source with the ast module and returns one dict with the keys name, total, covered, ratio, and missing for every function whose coverage ratio is below threshold. Every def and async def is inspected, at module level, inside classes, and inside other functions; name is the qualified name that joins enclosing class and function names with dots ('C.m' for a method, 'outer.inner' for a nested function). The executable lines of a function are the 1-based first lines of the ast statement nodes in its body, collected recursively through nested blocks (the bodies and else parts of if, for, while, with, try, and match statements, except handlers, and case bodies), so an if, elif, for, while, try, or with line counts because it starts a statement, while else, except, finally, and case lines do not, a statement spanning several lines counts only its first line, and blank and comment lines never count. The def line is not counted. A docstring (a string expression that is the first statement of the function body) is not counted. A nested def or class statement counts as one line of the enclosing function, but the statements inside it belong only to that nested definition. total is the number of executable lines, covered is how many of them are in executed_lines (line numbers in executed_lines that are not executable lines of the function are ignored), ratio is covered / total rounded to 3 decimals, and missing is the sorted list of executable lines that are not in executed_lines. A function with total 0 has ratio 1.0 and is never reported. A function is reported when its rounded ratio is strictly less than threshold. The result is sorted by ratio ascending and then by name. threshold outside the closed interval [0, 1] raises ValueError; invalid source raises SyntaxError (the exception from ast.parse propagates). Example: coverage_gaps('def f(x):\n    """doc"""\n    if x:\n        return 1\n    return 2\n\ndef g():\n    return 0\n', {3, 5, 8}) -> [{'name': 'f', 'total': 3, 'covered': 2, 'ratio': 0.667, 'missing': [4]}] because the executable lines of f are 3, 4, and 5, of which 3 and 5 were executed, and g is fully covered.

## Reference solution (src/solution.py)

```python
from __future__ import annotations

import ast

_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)
_SCOPES = _FUNCS + (ast.ClassDef,)


def _is_docstring(stmt: ast.stmt) -> bool:
    return (
        isinstance(stmt, ast.Expr)
        and isinstance(stmt.value, ast.Constant)
        and isinstance(stmt.value.value, str)
    )


def _lines(node: ast.AST, out: set[int]) -> None:
    """Collect first lines of statements, without entering nested definitions."""
    if isinstance(node, ast.stmt):
        out.add(node.lineno)
        if isinstance(node, _SCOPES):
            return
    for child in ast.iter_child_nodes(node):
        _lines(child, out)


def _executable_lines(func: ast.AST) -> set[int]:
    body = func.body
    if body and _is_docstring(body[0]):
        body = body[1:]
    lines: set[int] = set()
    for stmt in body:
        _lines(stmt, lines)
    return lines


def _collect(stmts, prefix: str, out: list[tuple[str, ast.AST]]) -> None:
    for node in stmts:
        if isinstance(node, _FUNCS):
            out.append((prefix + node.name, node))
            _collect(node.body, prefix + node.name + ".", out)
        elif isinstance(node, ast.ClassDef):
            _collect(node.body, prefix + node.name + ".", out)
        else:
            _collect(ast.iter_child_nodes(node), prefix, out)


def coverage_gaps(source: str, executed_lines: set[int], threshold: float = 0.8) -> list[dict]:
    if not 0 <= threshold <= 1:
        raise ValueError("threshold must be within [0, 1]")
    tree = ast.parse(source)
    functions: list[tuple[str, ast.AST]] = []
    _collect(tree.body, "", functions)
    gaps: list[dict] = []
    for name, func in functions:
        lines = _executable_lines(func)
        total = len(lines)
        covered = len(lines & set(executed_lines))
        ratio = round(covered / total, 3) if total else 1.0
        if ratio < threshold:
            gaps.append({
                "name": name,
                "total": total,
                "covered": covered,
                "ratio": ratio,
                "missing": sorted(lines - set(executed_lines)),
            })
    gaps.sort(key=lambda gap: (gap["ratio"], gap["name"]))
    return gaps
```

## Full test suite (tests/test_solution.py)

```python
from textwrap import dedent

import pytest

from src.solution import coverage_gaps


def _gap(name, total, covered, ratio, missing):
    return {"name": name, "total": total, "covered": covered, "ratio": ratio, "missing": missing}


def test_example_from_description():
    src = 'def f(x):\n    """doc"""\n    if x:\n        return 1\n    return 2\n\ndef g():\n    return 0\n'
    assert coverage_gaps(src, {3, 5, 8}) == [_gap("f", 3, 2, 0.667, [4])]


def test_uncovered_function_and_fully_covered_function():
    src = "def f():\n    a = 1\n    return a\n\ndef g():\n    return 2\n"
    assert coverage_gaps(src, {6}) == [_gap("f", 2, 0, 0.0, [2, 3])]
    assert coverage_gaps(src, {2, 3, 6}) == []


def test_empty_module_and_empty_executed_set():
    assert coverage_gaps("", set()) == []
    assert coverage_gaps("x = 1\n", set()) == []
    assert coverage_gaps("def f():\n    return 1\n", set()) == [_gap("f", 1, 0, 0.0, [2])]


def test_threshold_boundaries_at_below_and_above():
    src = "def f():\n    a = 1\n    return a\n"
    assert coverage_gaps(src, {2}, 0.5) == []
    assert coverage_gaps(src, {2}, 0.501) == [_gap("f", 2, 1, 0.5, [3])]
    assert coverage_gaps(src, {2}, 0.499) == []


def test_docstring_excluded_and_block_lines_counted_correctly():
    src = dedent(
        """
        def f(x):
            '''doc
            more'''
            if x == 1:
                y = 1
            elif x == 2:
                y = 2
            else:
                y = 3
            for i in x:
                pass
            else:
                y = 4
            return y
        """
    )
    # executable: 5 (if), 6, 7 (elif), 8, 10, 11 (for), 12, 14, 15
    assert coverage_gaps(src, set(), 1.0) == [_gap("f", 9, 0, 0.0, [5, 6, 7, 8, 10, 11, 12, 14, 15])]


def test_threshold_outside_range_raises_value_error():
    src = "def f():\n    return 1\n"
    with pytest.raises(ValueError):
        coverage_gaps(src, set(), 1.1)
    with pytest.raises(ValueError):
        coverage_gaps(src, set(), -0.1)
    assert coverage_gaps(src, set(), 0) == []
    assert coverage_gaps(src, set(), 1) == [_gap("f", 1, 0, 0.0, [2])]


def test_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        coverage_gaps("def f(:\n    return 1\n", set())


def test_nested_function_lines_belong_to_nested_function_only():
    src = dedent(
        """
        def outer():
            def inner():
                a = 1
                return a
            return inner
        """
    )
    assert coverage_gaps(src, {3, 6}) == [_gap("outer.inner", 2, 0, 0.0, [4, 5])]
    assert coverage_gaps(src, {4, 5}) == [_gap("outer", 2, 0, 0.0, [3, 6])]


def test_default_threshold_is_point_eight():
    four_of_five = "def f():\n    a = 1\n    b = 2\n    c = 3\n    d = 4\n    return a\n"
    assert coverage_gaps(four_of_five, {2, 3, 4, 5}) == []
    three_of_four = "def f():\n    a = 1\n    b = 2\n    c = 3\n    return a\n"
    assert coverage_gaps(three_of_four, {2, 3, 4}) == [_gap("f", 4, 3, 0.75, [5])]


def test_sorted_by_ratio_then_name():
    src = dedent(
        """
        def zeta():
            a = 1
            return a

        def alpha():
            a = 1
            return a

        def beta():
            a = 1
            b = 2
            c = 3
            return a
        """
    )
    result = coverage_gaps(src, {3, 7, 11, 12, 13}, 1.0)
    assert [g["name"] for g in result] == ["alpha", "zeta", "beta"]
    assert [g["ratio"] for g in result] == [0.5, 0.5, 0.75]


def test_multiline_statements_comments_and_try_parts():
    src = dedent(
        """
        def f(x):
            # a comment
            y = (x +
                 1)

            try:
                z = y
            except ValueError:
                z = 0
            finally:
                pass
            return z
        """
    )
    # executable: 4 (y=), 7 (try), 8, 10, 12, 13
    assert coverage_gaps(src, {4, 7, 8}, 1.0) == [_gap("f", 6, 3, 0.5, [10, 12, 13])]


def test_methods_async_and_docstring_only_function():
    src = dedent(
        """
        class C:
            def m(self):
                '''only a docstring'''

            async def run(self):
                await self.m()
                return 1
        """
    )
    assert coverage_gaps(src, set(), 1.0) == [_gap("C.run", 2, 0, 0.0, [7, 8])]
    assert coverage_gaps(src, {7}, 1.0) == [_gap("C.run", 2, 1, 0.5, [8])]


def test_ratio_rounded_to_three_decimals_and_missing_sorted():
    src = "def f():\n    a = 1\n    b = 2\n    c = 3\n    return a\n"
    assert coverage_gaps(src, {2}, 1.0) == [_gap("f", 4, 1, 0.25, [3, 4, 5])]
    three = "def f():\n    a = 1\n    b = 2\n    return a\n"
    assert coverage_gaps(three, {4}, 1.0) == [_gap("f", 3, 1, 0.333, [2, 3])]
    assert coverage_gaps(three, {4, 2}, 1.0) == [_gap("f", 3, 2, 0.667, [3])]
    assert coverage_gaps(three, {5, 4, 99}, 1.0) == [_gap("f", 3, 1, 0.333, [2, 3])]
```
