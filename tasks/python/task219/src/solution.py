from __future__ import annotations

import ast

_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)
_NESTED = _FUNCS + (ast.Lambda, ast.ClassDef, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)


def _target_names(target: ast.AST) -> list[str]:
    if isinstance(target, ast.Name):
        return [target.id]
    if isinstance(target, ast.Starred):
        return _target_names(target.value)
    if isinstance(target, (ast.Tuple, ast.List)):
        return [n for elt in target.elts for n in _target_names(elt)]
    return []


def _collect(node: ast.AST, writes: set[str], reads: set[str], declared: set[str], own: bool) -> None:
    """Walk a function; `own` is False once inside a nested scope (reads only)."""
    if own:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                writes.update(_target_names(t))
        elif isinstance(node, (ast.AugAssign, ast.NamedExpr, ast.For, ast.AsyncFor)):
            writes.update(_target_names(node.target))
        elif isinstance(node, ast.AnnAssign) and node.value is not None:
            writes.update(_target_names(node.target))
        elif isinstance(node, ast.withitem) and node.optional_vars is not None:
            writes.update(_target_names(node.optional_vars))
        elif isinstance(node, ast.ExceptHandler) and node.name:
            writes.add(node.name)
        elif isinstance(node, (ast.Global, ast.Nonlocal)):
            declared.update(node.names)
    if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
        reads.add(node.id)
    if isinstance(node, ast.AugAssign):
        # An augmented target is a read in any scope, nested ones included.
        reads.update(_target_names(node.target))
    for child in ast.iter_child_nodes(node):
        _collect(child, writes, reads, declared, own and not isinstance(child, _NESTED))


def _analyze(func: ast.AST) -> list[str]:
    writes: set[str] = set()
    reads: set[str] = set()
    declared: set[str] = set()
    for stmt in func.body:
        _collect(stmt, writes, reads, declared, not isinstance(stmt, _NESTED))
    args = func.args
    params = {a.arg for a in args.posonlyargs + args.args + args.kwonlyargs}
    params.update(a.arg for a in (args.vararg, args.kwarg) if a is not None)
    unused = writes - reads - declared - params
    return sorted(name for name in unused if not name.startswith("_"))


def _walk(stmts, prefix: str, out: dict[str, list[str]]) -> None:
    for node in stmts:
        if isinstance(node, _FUNCS + (ast.ClassDef,)):
            name = prefix + node.name
            if isinstance(node, _FUNCS):
                unused = _analyze(node)
                if unused:
                    out[name] = unused
            _walk(node.body, name + ".", out)
        else:
            _walk(ast.iter_child_nodes(node), prefix, out)


def unused_locals(source: str) -> dict[str, list[str]]:
    tree = ast.parse(source)
    result: dict[str, list[str]] = {}
    _walk(tree.body, "", result)
    return result
