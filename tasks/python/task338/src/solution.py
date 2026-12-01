import ast

_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)


def _is_parametrize(call: ast.expr) -> bool:
    if not isinstance(call, ast.Call):
        return False
    func = call.func
    if isinstance(func, ast.Name):
        return func.id == "parametrize"
    if isinstance(func, ast.Attribute) and func.attr == "parametrize":
        base = func.value
        if isinstance(base, ast.Name) and base.id == "mark":
            return True
        return (isinstance(base, ast.Attribute) and base.attr == "mark"
                and isinstance(base.value, ast.Name) and base.value.id == "pytest")
    return False


def _names(node: ast.expr):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [n.strip() for n in node.value.split(",") if n.strip()]
    if isinstance(node, (ast.List, ast.Tuple)) and all(isinstance(e, ast.Constant) and isinstance(e.value, str) for e in node.elts):
        return [e.value for e in node.elts]
    return None


def _elements(case: ast.expr) -> list:
    if (isinstance(case, ast.Call) and isinstance(case.func, ast.Attribute) and case.func.attr == "param"
            and isinstance(case.func.value, ast.Name) and case.func.value.id == "pytest"):
        return list(case.args)
    if isinstance(case, (ast.Tuple, ast.List)):
        return list(case.elts)
    return [case]


def _decorated(tree: ast.Module):
    for node in tree.body:
        if isinstance(node, _FUNCS):
            yield node.name, node
        elif isinstance(node, ast.ClassDef):
            for item in node.body:
                if isinstance(item, _FUNCS):
                    yield f"{node.name}.{item.name}", item


def _parametrizations(source: str):
    if not isinstance(source, str):
        raise TypeError("source must be a str")
    tree = ast.parse(source)
    for name, func in _decorated(tree):
        for dec in func.decorator_list:
            if not _is_parametrize(dec) or len(dec.args) < 2:
                continue
            names = _names(dec.args[0])
            cases = dec.args[1]
            if names is None or not isinstance(cases, (ast.List, ast.Tuple)):
                continue
            yield name, names, [_elements(c) for c in cases.elts]


def parametrize_duplicates(source: str) -> list:
    result = []
    for name, names, cases in _parametrizations(source):
        seen = set()
        dups = []
        for index, elements in enumerate(cases):
            key = tuple(ast.dump(e) for e in elements)
            if key in seen:
                dups.append(index)
            seen.add(key)
        if dups:
            result.append((name, ", ".join(names), dups))
    return result


def parametrize_arity_issues(source: str) -> list:
    return [(name, index) for name, names, cases in _parametrizations(source)
            for index, elements in enumerate(cases) if len(elements) != len(names)]
