from __future__ import annotations

import ast

_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)


def _functions(stmts: list[ast.stmt]):
    """Yield module-level functions and methods of classes at any class depth."""
    for stmt in stmts:
        if isinstance(stmt, _FUNCS):
            yield stmt
        elif isinstance(stmt, ast.ClassDef):
            yield from _functions(stmt.body)


def _is_pytest_raises(node: ast.AST) -> bool:
    return (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "raises"
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "pytest"
    )


def _has_assertion(func: ast.AST) -> bool:
    """Look only inside the body, not in decorators or default values."""
    return any(
        isinstance(n, ast.Assert) or _is_pytest_raises(n)
        for stmt in func.body
        for n in ast.walk(stmt)
    )


def _is_empty(func: ast.AST) -> bool:
    body = func.body
    first = body[0]
    if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
        body = body[1:]
    return all(isinstance(stmt, ast.Pass) for stmt in body)


def check_tests(source: str) -> list[str]:
    tree = ast.parse(source)
    messages: list[tuple[int, str]] = []
    for func in _functions(tree.body):
        name = func.name
        if name.startswith("_"):
            continue
        line = func.lineno
        if not name.startswith("test_"):
            if _has_assertion(func):
                messages.append((line, f"line {line}: function {name} does not start with test_"))
        elif _is_empty(func):
            messages.append((line, f"line {line}: test {name} is empty"))
        elif not _has_assertion(func):
            messages.append((line, f"line {line}: test {name} has no assertion"))
    messages.sort(key=lambda item: item[0])
    return [text for _, text in messages]
