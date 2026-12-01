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
