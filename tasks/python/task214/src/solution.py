from __future__ import annotations

import ast
import re

_UPPER = re.compile(r"[A-Z][A-Z0-9_]*")


def _is_number(node: ast.AST) -> bool:
    return (
        isinstance(node, ast.Constant)
        and isinstance(node.value, (int, float, complex))
        and not isinstance(node.value, bool)
    )


def _skipped(tree: ast.Module) -> set[int]:
    """Ids of subtrees that are never checked."""
    skip: set[int] = set()
    for stmt in tree.body:
        if isinstance(stmt, ast.Assign):
            targets = stmt.targets
        elif isinstance(stmt, ast.AnnAssign) and stmt.value is not None:
            targets = [stmt.target]
        else:
            continue
        if all(isinstance(t, ast.Name) and _UPPER.fullmatch(t.id) for t in targets):
            skip.add(id(stmt.value))
    for node in ast.walk(tree):
        if isinstance(node, ast.arguments):
            defaults = node.defaults + node.kw_defaults
            skip.update(id(d) for d in defaults if d is not None)
        elif isinstance(node, ast.Subscript):
            skip.add(id(node.slice))
    return skip


def _visit(node, skip, source, allowed, out) -> None:
    if id(node) in skip:
        return
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub) and _is_number(node.operand):
        if -node.operand.value not in allowed:
            text = "-" + ast.get_source_segment(source, node.operand)
            out.append((node.lineno, node.col_offset, text))
        return
    if _is_number(node):
        if node.value not in allowed:
            out.append((node.lineno, node.col_offset, ast.get_source_segment(source, node)))
        return
    for child in ast.iter_child_nodes(node):
        _visit(child, skip, source, allowed, out)


def magic_numbers(
    source: str, allowed: set[int | float] = {0, 1, -1, 2}
) -> list[tuple[int, int, str]]:
    tree = ast.parse(source)
    found: list[tuple[int, int, str]] = []
    _visit(tree, _skipped(tree), source, allowed, found)
    found.sort(key=lambda entry: (entry[0], entry[1]))
    return found
