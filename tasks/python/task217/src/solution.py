from __future__ import annotations

import ast
import builtins

_BUILTINS = frozenset(dir(builtins))
_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)


def _names(target: ast.AST) -> list[tuple[int, str]]:
    """(line, name) pairs bound by an assignment or loop target; attributes and subscripts give nothing."""
    if isinstance(target, ast.Name):
        return [(target.lineno, target.id)]
    if isinstance(target, ast.Starred):
        return _names(target.value)
    if isinstance(target, (ast.Tuple, ast.List)):
        return [pair for elt in target.elts for pair in _names(elt)]
    return []


def _bindings(node: ast.AST) -> list[tuple[int, str, str]]:
    line = getattr(node, "lineno", 0)
    if isinstance(node, ast.Assign):
        return [(ln, n, "assign") for t in node.targets for ln, n in _names(t)]
    if isinstance(node, (ast.AnnAssign, ast.AugAssign, ast.NamedExpr)):
        return [(ln, n, "assign") for ln, n in _names(node.target)]
    if isinstance(node, ast.withitem) and node.optional_vars is not None:
        return [(ln, n, "assign") for ln, n in _names(node.optional_vars)]
    if isinstance(node, ast.ExceptHandler) and node.name:
        return [(line, node.name, "assign")]
    if isinstance(node, ast.arg):
        return [(line, node.arg, "param")]
    if isinstance(node, _FUNCS):
        return [(line, node.name, "def")]
    if isinstance(node, ast.ClassDef):
        return [(line, node.name, "class")]
    if isinstance(node, (ast.Import, ast.ImportFrom)):
        out = []
        for alias in node.names:
            if alias.name != "*":
                alias_line = getattr(alias, "lineno", line)
                out.append((alias_line, alias.asname or alias.name.split(".")[0], "import"))
        return out
    if isinstance(node, (ast.For, ast.AsyncFor, ast.comprehension)):
        return [(ln, n, "for") for ln, n in _names(node.target)]
    return []


def shadowed_builtins(source: str) -> list[tuple[int, str, str]]:
    tree = ast.parse(source)
    found = [
        entry
        for node in ast.walk(tree)
        for entry in _bindings(node)
        if entry[1] in _BUILTINS and not entry[1].startswith("_")
    ]
    return sorted(found)


def has_shadowing(source: str) -> bool:
    return bool(shadowed_builtins(source))
