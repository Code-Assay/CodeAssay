from __future__ import annotations

import ast

_TERMINAL = (ast.Return, ast.Raise, ast.Break, ast.Continue)
_TRIES = (ast.Try,) + ((ast.TryStar,) if hasattr(ast, "TryStar") else ())


def _block_terminates(stmts: list[ast.stmt]) -> bool:
    return any(_terminates(stmt) for stmt in stmts)


def _terminates(stmt: ast.stmt) -> bool:
    if isinstance(stmt, _TERMINAL):
        return True
    if isinstance(stmt, ast.If) and stmt.orelse:
        return _block_terminates(stmt.body) and _block_terminates(stmt.orelse)
    return False


def _child_blocks(stmt: ast.stmt) -> list[list[ast.stmt]]:
    if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return [stmt.body]
    if isinstance(stmt, (ast.If, ast.For, ast.AsyncFor, ast.While)):
        return [stmt.body, stmt.orelse]
    if isinstance(stmt, (ast.With, ast.AsyncWith)):
        return [stmt.body]
    if isinstance(stmt, _TRIES):
        blocks = [stmt.body, stmt.orelse, stmt.finalbody]
        blocks.extend(handler.body for handler in stmt.handlers)
        return blocks
    if isinstance(stmt, ast.Match):
        return [case.body for case in stmt.cases]
    return []


def _scan(stmts: list[ast.stmt], found: set[int]) -> None:
    for index, stmt in enumerate(stmts):
        if _terminates(stmt) and index + 1 < len(stmts):
            found.add(stmts[index + 1].lineno)
            break
    for stmt in stmts:
        for block in _child_blocks(stmt):
            _scan(block, found)


def unreachable(source: str) -> list[int]:
    tree = ast.parse(source)
    found: set[int] = set()
    _scan(tree.body, found)
    return sorted(found)
