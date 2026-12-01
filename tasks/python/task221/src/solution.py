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
