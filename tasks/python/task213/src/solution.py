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
