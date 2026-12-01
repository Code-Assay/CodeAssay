# task212: Function Length Linter

## Description

long_functions(source: str, max_statements: int = 20) -> list[tuple[str, int, int]] parses a string of Python source with the ast module and returns, for every def or async def whose body contains more than max_statements statements, a tuple (qualified_name, line, statement_count) where line is the 1-based line of the def. A statement is any ast.stmt node found in the function body, counted recursively: a compound statement such as if, for, while, with, try, or match counts as one statement and every statement inside its blocks, else parts, except handlers, and case bodies counts as well. A nested def, async def, or class statement counts as one statement, but the statements inside its body are not counted for the enclosing function; a nested function is measured on its own and reported separately. A docstring, meaning a string expression statement that is the first statement of the function body, does not count. Qualified names join class names with a dot ('Outer.Inner.method' for methods) and use '.<locals>.' for functions defined inside functions ('outer.<locals>.inner', or 'C.m.<locals>.helper' for a function inside a method). Functions with exactly max_statements statements are not reported. The result is sorted ascending by line. Invalid source raises SyntaxError (the exception from ast.parse propagates). max_statements < 1 raises ValueError. Example: long_functions('def f(x):\n    """doc"""\n    if x:\n        y = 1\n        z = 2\n    return y\n', 3) -> [('f', 1, 4)] because the if, the two assignments, and the return give 4 statements and the docstring is not counted.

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


def _count_node(node: ast.AST) -> int:
    count = 1 if isinstance(node, ast.stmt) else 0
    if isinstance(node, _SCOPES):
        return count
    return count + sum(_count_node(child) for child in ast.iter_child_nodes(node))


def _body_count(func: ast.AST) -> int:
    body = func.body
    if body and _is_docstring(body[0]):
        body = body[1:]
    return sum(_count_node(stmt) for stmt in body)


def _collect(nodes, prefix: str, out: list[tuple[str, int, int]]) -> None:
    for node in nodes:
        if isinstance(node, _FUNCS):
            name = prefix + node.name
            out.append((name, node.lineno, _body_count(node)))
            _collect(node.body, name + ".<locals>.", out)
        elif isinstance(node, ast.ClassDef):
            _collect(node.body, prefix + node.name + ".", out)
        else:
            _collect(ast.iter_child_nodes(node), prefix, out)


def long_functions(source: str, max_statements: int = 20) -> list[tuple[str, int, int]]:
    if max_statements < 1:
        raise ValueError("max_statements must be >= 1")
    tree = ast.parse(source)
    found: list[tuple[str, int, int]] = []
    _collect(tree.body, "", found)
    result = [entry for entry in found if entry[2] > max_statements]
    result.sort(key=lambda entry: entry[1])
    return result
```

## Full test suite (tests/test_solution.py)

```python
from textwrap import dedent

import pytest

from src.solution import long_functions


def _func_with(n_statements: int, name: str = "f") -> str:
    lines = [f"def {name}():"] + [f"    x{i} = {i}" for i in range(n_statements)]
    return "\n".join(lines) + "\n"


def test_example_from_description():
    src = 'def f(x):\n    """doc"""\n    if x:\n        y = 1\n        z = 2\n    return y\n'
    assert long_functions(src, 3) == [("f", 1, 4)]


def test_method_uses_class_dot_name():
    src = dedent(
        """
        class C:
            def m(self):
                a = 1
                b = 2
                c = 3
                return a + b + c
        """
    )
    assert long_functions(src, 3) == [("C.m", 3, 4)]


def test_empty_module():
    assert long_functions("", 1) == []


def test_default_threshold_exactly_twenty_not_reported():
    assert long_functions(_func_with(20)) == []


def test_default_threshold_twenty_one_reported():
    assert long_functions(_func_with(21)) == [("f", 1, 21)]


def test_below_threshold_not_reported():
    assert long_functions(_func_with(4), 5) == []
    assert long_functions(_func_with(19)) == []


def test_nested_function_counts_as_one_statement_and_is_reported_separately():
    src = dedent(
        """
        def outer():
            def inner():
                a = 1
                b = 2
                c = 3
            return inner
        """
    )
    # outer: the def statement and the return = 2; inner: 3 statements.
    assert long_functions(src, 2) == [("outer.<locals>.inner", 3, 3)]
    assert long_functions(src, 1) == [("outer", 2, 2), ("outer.<locals>.inner", 3, 3)]


def test_docstring_not_counted_but_later_string_expression_is():
    with_doc = 'def f():\n    "doc"\n    a = 1\n    b = 2\n    c = 3\n'
    assert long_functions(with_doc, 3) == []
    later_string = 'def f():\n    a = 1\n    "note"\n    b = 2\n    c = 3\n'
    assert long_functions(later_string, 3) == [("f", 1, 4)]


def test_nested_statements_counted_recursively():
    src = dedent(
        """
        def f(xs):
            for x in xs:
                if x:
                    try:
                        print(x)
                    except ValueError:
                        pass
                    else:
                        return x
            return None
        """
    )
    # for, if, try, print, pass, return x, return None = 7
    assert long_functions(src, 6) == [("f", 2, 7)]
    assert long_functions(src, 7) == []


def test_nested_class_qualified_name():
    src = dedent(
        """
        class Outer:
            class Inner:
                def m(self):
                    a = 1
                    return a
        """
    )
    assert long_functions(src, 1) == [("Outer.Inner.m", 4, 2)]


def test_sorted_by_line_not_by_count():
    src = _func_with(3, "short_first") + _func_with(2, "second")
    assert long_functions(src, 1) == [("short_first", 1, 3), ("second", 5, 2)]


def test_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        long_functions("def f(:\n")


def test_max_statements_zero_raises_value_error():
    with pytest.raises(ValueError):
        long_functions("def f():\n    pass\n", 0)


def test_max_statements_one_is_valid():
    assert long_functions(_func_with(2), 1) == [("f", 1, 2)]
    assert long_functions(_func_with(1), 1) == []
```
