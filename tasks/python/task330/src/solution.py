import ast

_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)


def _is_fixture_decorator(node: ast.expr) -> bool:
    target = node.func if isinstance(node, ast.Call) else node
    if isinstance(target, ast.Attribute):
        return target.attr == "fixture" and isinstance(target.value, ast.Name) and target.value.id == "pytest"
    return isinstance(target, ast.Name) and target.id == "fixture"


def _params(func) -> list:
    args = func.args
    return [a.arg for a in args.posonlyargs + args.args + args.kwonlyargs]


def _parse(source: str) -> ast.Module:
    if not isinstance(source, str):
        raise TypeError("source must be a str")
    return ast.parse(source)


def fixture_graph(source: str) -> dict:
    tree = _parse(source)
    fixtures = [n for n in tree.body if isinstance(n, _FUNCS) and any(_is_fixture_decorator(d) for d in n.decorator_list)]
    names = {f.name for f in fixtures}
    return {f.name: sorted(p for p in _params(f) if p in names) for f in fixtures}


def fixture_cycles(source: str) -> list:
    graph = fixture_graph(source)
    cycles = set()

    def walk(start: str, node: str, path: list, seen: set) -> None:
        for nxt in graph.get(node, []):
            if nxt == start:
                cycle = path[:]
                smallest = cycle.index(min(cycle))
                cycles.add(tuple(cycle[smallest:] + cycle[:smallest]))
            elif nxt not in seen:
                walk(start, nxt, path + [nxt], seen | {nxt})

    for name in graph:
        walk(name, name, [name], {name})
    return sorted(list(c) for c in cycles)


def missing_fixtures(source: str) -> dict:
    tree = _parse(source)
    fixtures = set(fixture_graph(source))
    result = {}
    for node in tree.body:
        if isinstance(node, _FUNCS) and node.name.startswith("test_"):
            missing = sorted(p for p in _params(node) if p not in fixtures and p != "request")
            if missing:
                result[node.name] = missing
    return result
