import ast

_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)


def _is_raises(call: ast.expr) -> bool:
    if not isinstance(call, ast.Call):
        return False
    func = call.func
    if isinstance(func, ast.Attribute):
        return func.attr == "raises" and isinstance(func.value, ast.Name) and func.value.id == "pytest"
    return isinstance(func, ast.Name) and func.id == "raises"


def _count(body: list) -> int:
    total = 0
    stack = list(body)
    while stack:
        node = stack.pop()
        if isinstance(node, _FUNCS + (ast.ClassDef,)):
            continue
        if isinstance(node, ast.Assert):
            total += 1
        elif isinstance(node, (ast.With, ast.AsyncWith)):
            total += sum(1 for item in node.items if _is_raises(item.context_expr))
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.stmt) or isinstance(child, (ast.ExceptHandler, ast.match_case)):
                stack.append(child)
    return total


def _tests(tree: ast.Module):
    for node in tree.body:
        if isinstance(node, _FUNCS) and node.name.startswith("test_"):
            yield node.name, node
        elif isinstance(node, ast.ClassDef):
            for item in node.body:
                if isinstance(item, _FUNCS) and item.name.startswith("test_"):
                    yield f"{node.name}.{item.name}", item


def assertion_density(source: str, min_asserts: int = 1) -> dict:
    if not isinstance(source, str):
        raise TypeError("source must be a str")
    if isinstance(min_asserts, bool) or not isinstance(min_asserts, int) or min_asserts < 0:
        raise ValueError("min_asserts must be a non-negative int")
    tree = ast.parse(source)
    per_test = {name: _count(node.body) for name, node in _tests(tree)}
    mean = round(sum(per_test.values()) / len(per_test), 2) if per_test else 0.0
    weak = sorted(name for name, count in per_test.items() if count < min_asserts)
    return {"per_test": per_test, "mean": mean, "weak": weak}
