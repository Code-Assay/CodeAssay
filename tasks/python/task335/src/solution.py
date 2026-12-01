import ast

_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)


def _targets(node: ast.expr):
    if isinstance(node, ast.Name):
        yield node.id
    elif isinstance(node, (ast.Tuple, ast.List)):
        for elt in node.elts:
            yield from _targets(elt)
    elif isinstance(node, ast.Starred):
        yield from _targets(node.value)


def _module_names(tree: ast.Module) -> set:
    names = set()
    for node in tree.body:
        if isinstance(node, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            if isinstance(node, ast.AnnAssign) and node.value is None:
                continue
            for t in targets:
                names.update(_targets(t))
        elif isinstance(node, (ast.For, ast.AsyncFor)):
            names.update(_targets(node.target))
        elif isinstance(node, _FUNCS + (ast.ClassDef,)):
            names.add(node.name)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                names.add((alias.asname or alias.name).split(".")[0])
    return names


_COMPS = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)


def _arg_names(args: ast.arguments) -> set:
    names = {a.arg for a in args.posonlyargs + args.args + args.kwonlyargs}
    for extra in (args.vararg, args.kwarg):
        if extra:
            names.add(extra.arg)
    return names


def _own_nodes(func):
    """Nodes of a function body, not descending into nested functions, classes, lambdas, or comprehensions."""
    stack = list(func.body)
    while stack:
        node = stack.pop()
        if isinstance(node, _FUNCS + (ast.ClassDef, ast.Lambda) + _COMPS):
            continue
        yield node
        stack.extend(ast.iter_child_nodes(node))


def _bound_in(func) -> set:
    """Names bound inside a function body, excluding nested scopes."""
    bound = _arg_names(func.args)
    stack = list(func.body)
    while stack:
        node = stack.pop()
        if isinstance(node, _FUNCS + (ast.ClassDef,)):
            bound.add(node.name)
            continue
        if isinstance(node, (ast.Lambda,) + _COMPS):
            continue
        if isinstance(node, (ast.Global, ast.Nonlocal)):
            bound.update(node.names)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            bound.add(node.id)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            bound.update((a.asname or a.name).split(".")[0] for a in node.names)
        elif isinstance(node, ast.ExceptHandler) and node.name:
            bound.add(node.name)
        stack.extend(ast.iter_child_nodes(node))
    return bound


def _loads_in(func) -> set:
    loads = set()
    stack = [(node, frozenset()) for node in func.body]
    while stack:
        node, shadow = stack.pop()
        if isinstance(node, _FUNCS + (ast.ClassDef,)):
            continue
        if isinstance(node, ast.Lambda):
            shadow = shadow | _arg_names(node.args)
        elif isinstance(node, _COMPS):
            shadow = shadow | {name for gen in node.generators for name in _targets(gen.target)}
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id not in shadow:
            loads.add(node.id)
        stack.extend((child, shadow) for child in ast.iter_child_nodes(node))
    return loads


def global_usage(source: str) -> dict:
    if not isinstance(source, str):
        raise TypeError("source must be a str")
    tree = ast.parse(source)
    module_names = _module_names(tree)
    declarations, writes, reads = [], set(), set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Global, ast.Nonlocal)):
            kind = "global" if isinstance(node, ast.Global) else "nonlocal"
            declarations.extend((node.lineno, kind, name) for name in node.names)
    for func in [n for n in ast.walk(tree) if isinstance(n, _FUNCS)]:
        own = list(_own_nodes(func))
        globals_here = {name for stmt in own if isinstance(stmt, ast.Global) for name in stmt.names}
        for node in own:
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store) and node.id in globals_here and node.id in module_names:
                writes.add(node.id)
        bound = _bound_in(func)
        reads.update(name for name in _loads_in(func) if name in module_names and name not in bound)
    return {"declarations": sorted(declarations), "writes": sorted(writes), "reads": sorted(reads)}
