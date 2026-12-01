import ast

_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)


def _exported(tree: ast.Module) -> set:
    names = set()
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "__all__" for t in node.targets):
            if isinstance(node.value, (ast.List, ast.Tuple)):
                names.update(e.value for e in node.value.elts if isinstance(e, ast.Constant) and isinstance(e.value, str))
    return names


def _references(node: ast.AST) -> set:
    refs = set()
    for child in ast.walk(node):
        if isinstance(child, ast.Name) and isinstance(child.ctx, ast.Load):
            refs.add(child.id)
        elif isinstance(child, ast.Attribute):
            refs.add(child.attr)
    return refs


def unused_functions(source: str) -> list:
    if not isinstance(source, str):
        raise TypeError("source must be a str")
    tree = ast.parse(source)
    exported = _exported(tree)
    candidates = [n for n in tree.body if isinstance(n, _FUNCS)]
    result = []
    for func in candidates:
        name = func.name
        if name.startswith("__") and name.endswith("__") or name in exported or func.decorator_list:
            continue
        refs = set()
        for node in tree.body:
            if node is func:
                continue
            refs |= _references(node)
        if name not in refs:
            result.append((func.lineno, name))
    return sorted(result)
