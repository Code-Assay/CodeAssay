# task342: Cognitive Complexity Calculator

## Description

Implement cognitive_complexity(source: str) -> dict[str, int] and functions_over(source: str, limit: int) -> list[str]. Parse source with ast. Score every module-level function and every method of a module-level class (qualified as Class.method), where the nesting level starts at 0 inside the function body. Walking the function body: an if statement adds 1 plus the nesting level, each of its elif branches (an If node that is the only statement in an orelse) adds 1 without nesting, and a final else block adds 1 without nesting; a for, async for, while, or try statement adds 1 plus the nesting level (the try counts once, its except handlers add 1 each without nesting); a with statement adds nothing; the bodies of if, elif, else, for, while, try, except, and with blocks are one nesting level deeper; a nested function or class definition adds 1 plus the nesting level and its body is one level deeper and contributes to the enclosing function's score; a boolean expression adds 1 for each run of equal operators when its operators are read left to right, which is 1 plus the number of operator changes (a and b and c adds 1; a and b or c adds 2); parentheses do not matter, and the operators of a boolean sub-expression that is a direct operand join the same left to right sequence, so (a and b) and c adds 1 and a and (b or c) and d adds 3; a call to the function's own simple name adds 1 per call. functions_over returns the sorted names whose score exceeds limit; limit < 0 (or bool) raises ValueError. Invalid source raises SyntaxError; non-str source raises TypeError. Example: def f(a, b): if a: for x in b: if x: return 1 scores 1 + (1 + 1) + (1 + 2) = 6, and def g(a, b, c): return a and b or c scores 2.

## Reference solution (src/solution.py)

```python
import ast

_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)


def _flatten(node: ast.BoolOp, ops: list, leaves: list) -> None:
    """Operators of a boolean expression in left to right order, ignoring grouping."""
    for index, value in enumerate(node.values):
        if isinstance(value, ast.BoolOp):
            _flatten(value, ops, leaves)
        else:
            leaves.append(value)
        if index < len(node.values) - 1:
            ops.append(type(node.op))


def _bool_ops(node: ast.expr) -> int:
    score = 0
    stack = [node]
    while stack:
        n = stack.pop()
        if isinstance(n, ast.BoolOp):
            ops: list = []
            leaves: list = []
            _flatten(n, ops, leaves)
            score += 1 + sum(1 for a, b in zip(ops, ops[1:]) if a is not b)
            stack.extend(leaves)
        else:
            stack.extend(ast.iter_child_nodes(n))
    return score


def _expr_score(node: ast.AST, own_name: str) -> int:
    score = 0
    for child in ast.walk(node):
        if isinstance(child, ast.Call) and isinstance(child.func, ast.Name) and child.func.id == own_name:
            score += 1
    return score


def _stmt_exprs(stmt: ast.stmt):
    """Expressions directly attached to a statement (not its child blocks)."""
    for field, value in ast.iter_fields(stmt):
        if field in ("body", "orelse", "finalbody", "handlers"):
            continue
        if isinstance(value, ast.expr):
            yield value
        elif isinstance(value, list):
            for item in value:
                if isinstance(item, ast.expr):
                    yield item
                elif isinstance(item, ast.withitem):
                    yield item.context_expr


def _block(body: list, level: int, own_name: str) -> int:
    score = 0
    for stmt in body:
        for expr in _stmt_exprs(stmt):
            score += _bool_ops(expr) + _expr_score(expr, own_name)
        if isinstance(stmt, ast.If):
            score += 1 + level + _block(stmt.body, level + 1, own_name)
            orelse = stmt.orelse
            while len(orelse) == 1 and isinstance(orelse[0], ast.If):
                elif_node = orelse[0]
                for expr in _stmt_exprs(elif_node):
                    score += _bool_ops(expr) + _expr_score(expr, own_name)
                score += 1 + _block(elif_node.body, level + 1, own_name)
                orelse = elif_node.orelse
            if orelse:
                score += 1 + _block(orelse, level + 1, own_name)
        elif isinstance(stmt, (ast.For, ast.AsyncFor, ast.While)):
            score += 1 + level + _block(stmt.body, level + 1, own_name) + _block(stmt.orelse, level + 1, own_name)
        elif isinstance(stmt, (ast.Try, getattr(ast, "TryStar", ast.Try))):
            score += 1 + level + _block(stmt.body, level + 1, own_name)
            for handler in stmt.handlers:
                score += 1 + _block(handler.body, level + 1, own_name)
            score += _block(stmt.orelse, level + 1, own_name) + _block(stmt.finalbody, level + 1, own_name)
        elif isinstance(stmt, (ast.With, ast.AsyncWith)):
            score += _block(stmt.body, level + 1, own_name)
        elif isinstance(stmt, _FUNCS + (ast.ClassDef,)):
            score += 1 + level + _block(stmt.body, level + 1, own_name)
    return score


def cognitive_complexity(source: str) -> dict:
    if not isinstance(source, str):
        raise TypeError("source must be a str")
    tree = ast.parse(source)
    scores = {}
    for node in tree.body:
        if isinstance(node, _FUNCS):
            scores[node.name] = _block(node.body, 0, node.name)
        elif isinstance(node, ast.ClassDef):
            for item in node.body:
                if isinstance(item, _FUNCS):
                    scores[f"{node.name}.{item.name}"] = _block(item.body, 0, item.name)
    return scores


def functions_over(source: str, limit: int) -> list:
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 0:
        raise ValueError("limit must be a non-negative int")
    return sorted(name for name, score in cognitive_complexity(source).items() if score > limit)
```

## Full test suite (tests/test_solution.py)

```python
import textwrap

import pytest

from src.solution import cognitive_complexity, functions_over


def cc(text):
    return cognitive_complexity(textwrap.dedent(text).lstrip("\n"))


def test_worked_examples():
    assert cc("""
    def f(a, b):
        if a:
            for x in b:
                if x:
                    return 1
    """) == {"f": 6}
    assert cc("def g(a, b, c):\n    return a and b or c\n") == {"g": 2}


def test_straight_line_function_scores_zero():
    assert cc("def f(x):\n    y = x + 1\n    return y\n") == {"f": 0}


def test_invalid_source_and_limit():
    with pytest.raises(SyntaxError):
        cognitive_complexity("def f(:")
    with pytest.raises(TypeError):
        cognitive_complexity(None)
    with pytest.raises(ValueError):
        functions_over("def f(): pass", -1)
    with pytest.raises(ValueError):
        functions_over("def f(): pass", True)


def test_elif_and_else_do_not_add_nesting():
    assert cc("""
    def f(a):
        if a == 1:
            return 1
        elif a == 2:
            return 2
        else:
            return 3
    """) == {"f": 3}


def test_boolean_operator_runs():
    assert cc("def f(a, b, c, d):\n    return a and b and c and d\n") == {"f": 1}
    assert cc("def f(a, b, c, d):\n    return (a and b) or (c and d)\n") == {"f": 3}
    assert cc("def f(a, b):\n    return not a or b\n") == {"f": 1}


def test_try_except_and_with():
    assert cc("""
    def f():
        try:
            g()
        except ValueError:
            pass
        except KeyError:
            if x:
                pass
        with lock:
            if y:
                pass
    """) == {"f": 1 + 1 + 1 + 2 + 2}


def test_nested_function_and_recursion():
    assert cc("""
    def f(n):
        def helper():
            if n:
                return f(n - 1)
        return helper()
    """) == {"f": 1 + 2 + 1}


def test_methods_are_qualified_and_nested_classes_ignored_at_top_level():
    assert cc("""
    class A:
        def m(self, x):
            while x:
                x -= 1
        class Inner:
            def deep(self):
                if True:
                    pass
    """) == {"A.m": 1}


def test_functions_over_sorted():
    src = "def b():\n    if x:\n        pass\ndef a():\n    if x:\n        if y:\n            pass\ndef c():\n    pass\n"
    assert functions_over(src, 0) == ["a", "b"]
    assert functions_over(src, 1) == ["a"]
    assert functions_over(src, 3) == []


def test_loop_else_and_while_nesting():
    assert cc("""
    def f(xs):
        for x in xs:
            while x:
                x -= 1
        else:
            return 0
    """) == {"f": 1 + 2}


def test_boolean_ops_inside_conditions_count_with_the_statement():
    assert cc("""
    def f(a, b):
        if a and b:
            return 1
        return a or b
    """) == {"f": 3}


def test_empty_module_and_async_function():
    assert cognitive_complexity("") == {}
    assert cc("""
    async def f(xs):
        async for x in xs:
            if x:
                pass
    """) == {"f": 3}


def test_nested_blocks_in_every_kind_of_branch_are_scored():
    source = "\n".join([
        "def f(a, b, c):",
        "    if a:",
        "        pass",
        "    elif b and f(0):",
        "        if a:",
        "            pass",
        "    else:",
        "        while a:",
        "            try:",
        "                pass",
        "            except KeyError:",
        "                pass",
        "    for x in b:",
        "        pass",
        "    else:",
        "        if c:",
        "            pass",
        "    try:",
        "        if a:",
        "            pass",
        "    except ValueError:",
        "        if b:",
        "            pass",
        "    else:",
        "        if c:",
        "            pass",
        "    finally:",
        "        if a:",
        "            pass",
        "    def inner():",
        "        if a:",
        "            pass",
        "    if a:",
        "        @deco(b or c)",
        "        def inner2():",
        "            pass",
        "    return f(1) + f(2)",
    ]) + "\n"
    # if 1, elif 1+1+1 (bool op and own call), nested if 2, else 1, while 2,
    # try at level 2 is 3 plus 1 for its handler, for 1, for-else if 2,
    # try 1, try-body if 2, except 1, except if 2, try-else if 2, finally if 2,
    # inner 1, inner if 2, if 1, decorator bool 1, inner2 2, two recursive calls 2
    assert cognitive_complexity(source) == {"f": 35}


def test_parenthesized_and_nested_boolean_runs():
    assert cc("def f(a, b, c):\n    return (a and b) and c\n") == {"f": 1}
    assert cc("def f(a, b, c, d):\n    return a and (b or c) and d\n") == {"f": 3}
    assert cc("def f(a, b, c):\n    return a and (b and c)\n") == {"f": 1}
    assert cc("def f(a, b, c):\n    return a and not (b or c)\n") == {"f": 2}
```
