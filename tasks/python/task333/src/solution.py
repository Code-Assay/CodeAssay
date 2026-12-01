import ast

_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)


def _is_bool_literal(node: ast.expr) -> bool:
    return isinstance(node, ast.Constant) and isinstance(node.value, bool)


def _callee(node: ast.expr):
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
        return ".".join(reversed(parts))
    return "<expr>"


def _parse(source: str) -> ast.Module:
    if not isinstance(source, str):
        raise TypeError("source must be a str")
    return ast.parse(source)


def boolean_traps(source: str, allow=frozenset()) -> list:
    tree = _parse(source)
    found = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        callee = _callee(node.func)
        if callee in allow:
            continue
        for position, arg in enumerate(node.args):
            if _is_bool_literal(arg):
                found.append((node.lineno, callee, position))
    return sorted(found, key=lambda item: (item[0], item[2], item[1]))


def boolean_parameters(source: str) -> list:
    tree = _parse(source)
    found = []

    def visit(body, prefix: str) -> None:
        for node in body:
            if isinstance(node, _FUNCS):
                name = prefix + node.name
                params = node.args.posonlyargs + node.args.args
                defaults = node.args.defaults
                for param, default in zip(params[len(params) - len(defaults):], defaults):
                    if _is_bool_literal(default):
                        found.append((node.lineno, name, param.arg))
                visit(node.body, name + ".")
            elif isinstance(node, ast.ClassDef):
                visit(node.body, prefix + node.name + ".")
            else:
                for child in ast.iter_child_nodes(node):
                    if isinstance(child, ast.stmt):
                        visit([child], prefix)
                    elif isinstance(getattr(child, "body", None), list):
                        visit(child.body, prefix)

    visit(tree.body, "")
    return sorted(found, key=lambda item: item[0])
