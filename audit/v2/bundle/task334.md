# task334: Exception Chaining Checker

## Description

Implement raise_without_from(source: str) -> list[int] and swallowed_exceptions(source: str) -> list[int]. Parse source with ast. raise_without_from returns the line numbers of raise statements that have an exception expression and no from clause and that appear inside the body of an except handler, at any depth of nested blocks inside that handler but not inside a function or class definition nested in it; a bare raise (no expression) is fine, and raise X from e or raise X from None is fine. swallowed_exceptions returns the line numbers of except handlers whose body consists only of pass statements, only a docstring-like string expression, only continue, or any combination of those. Both lists are sorted ascending without duplicates. Invalid source raises SyntaxError; non-str source raises TypeError. Example: the module try: f() except ValueError: raise RuntimeError(1) with the raise on line 4 gives raise_without_from == [4], and an except handler on line 3 whose body is only pass gives swallowed_exceptions == [3].

## Reference solution (src/solution.py)

```python
import ast

_SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


def _parse(source: str) -> ast.Module:
    if not isinstance(source, str):
        raise TypeError("source must be a str")
    return ast.parse(source)


def _raises_in(body: list) -> list:
    lines = []
    stack = list(body)
    while stack:
        node = stack.pop()
        if isinstance(node, _SCOPES):
            continue
        if isinstance(node, ast.Raise) and node.exc is not None and node.cause is None:
            lines.append(node.lineno)
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.stmt, ast.ExceptHandler, ast.match_case)):
                stack.append(child)
    return lines


def raise_without_from(source: str) -> list:
    tree = _parse(source)
    lines = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler):
            lines.update(_raises_in(node.body))
    return sorted(lines)


def _is_noop(stmt: ast.stmt) -> bool:
    if isinstance(stmt, (ast.Pass, ast.Continue)):
        return True
    return isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant) and isinstance(stmt.value.value, str)


def swallowed_exceptions(source: str) -> list:
    tree = _parse(source)
    lines = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler) and all(_is_noop(s) for s in node.body):
            lines.add(node.lineno)
    return sorted(lines)
```

## Full test suite (tests/test_solution.py)

```python
import textwrap

import pytest

from src.solution import raise_without_from, swallowed_exceptions


def src(text):
    return textwrap.dedent(text).lstrip("\n")


def test_worked_examples():
    assert raise_without_from("try:\n    f()\nexcept ValueError:\n    raise RuntimeError(1)\n") == [4]
    assert swallowed_exceptions("try:\n    f()\nexcept ValueError:\n    pass\n") == [3]


def test_chained_and_bare_raises_are_fine():
    code = src("""
    try:
        f()
    except ValueError as e:
        raise RuntimeError(1) from e
    except KeyError:
        raise
    except TypeError:
        raise RuntimeError(2) from None
    """)
    assert raise_without_from(code) == []


def test_invalid_source_and_non_str():
    with pytest.raises(SyntaxError):
        raise_without_from("try:")
    with pytest.raises(TypeError):
        swallowed_exceptions(None)


def test_raise_outside_handler_is_not_reported():
    code = src("""
    def f(x):
        if x:
            raise ValueError(x)
    try:
        f(1)
    except ValueError:
        log()
    """)
    assert raise_without_from(code) == []


def test_nested_blocks_inside_handler_are_scanned():
    code = src("""
    try:
        f()
    except Exception:
        if cond:
            for _ in range(2):
                raise RuntimeError()
        with lock:
            raise ValueError()
    """)
    assert raise_without_from(code) == [6, 8]


def test_nested_function_inside_handler_is_not_scanned():
    code = src("""
    try:
        f()
    except Exception:
        def helper():
            raise RuntimeError()
        class K:
            def m(self):
                raise ValueError()
        helper()
    """)
    assert raise_without_from(code) == []


def test_swallowed_variants():
    code = src("""
    try:
        f()
    except A:
        \"\"\"ignored\"\"\"
    except B:
        pass
        pass
    except C:
        log()
    for x in xs:
        try:
            g(x)
        except D:
            continue
    """)
    assert swallowed_exceptions(code) == [3, 5, 13]


def test_handler_with_docstring_then_real_work_is_not_swallowed():
    code = src("""
    try:
        f()
    except A:
        \"\"\"note\"\"\"
        handle()
    """)
    assert swallowed_exceptions(code) == []


def test_empty_module_and_no_duplicates():
    assert raise_without_from("") == []
    assert swallowed_exceptions("") == []
    code = src("""
    try:
        f()
    except A:
        try:
            g()
        except B:
            raise C()
    """)
    assert raise_without_from(code) == [7]


def test_try_star_handlers_are_included():
    code = src("""
    try:
        f()
    except* ValueError:
        raise RuntimeError()
    except* KeyError:
        pass
    """)
    assert raise_without_from(code) == [4]
    assert swallowed_exceptions(code) == [5]


def test_raise_in_else_or_finally_is_not_in_handler():
    code = src("""
    try:
        f()
    except A:
        log()
    else:
        raise B()
    finally:
        raise C()
    """)
    assert raise_without_from(code) == []


def test_nested_definitions_in_a_later_handler_do_not_hide_earlier_raises():
    source = (
        "try:\n"
        "    f()\n"
        "except ValueError:\n"
        "    raise RuntimeError(1)\n"
        "except KeyError:\n"
        "    raise RuntimeError(3)\n"
        "    def helper():\n"
        "        raise RuntimeError(2)\n"
        "    class Inner:\n"
        "        pass\n"
    )
    assert raise_without_from(source) == [4, 6]
```
