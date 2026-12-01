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
