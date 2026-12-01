import ast

_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)
_RANDOM = {"random", "randint", "choice", "shuffle"}
_CLOCK = {("time", "time"), ("datetime", "now"), ("datetime", "utcnow"), ("date", "today")}
_NETWORK = {("requests", "get"), ("socket", "create_connection")}


def _attr_chain(node: ast.expr):
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
        return tuple(reversed(parts))
    return None


def _signal(call: ast.Call, seeded: bool):
    chain = _attr_chain(call.func)
    if not chain or len(chain) < 2:
        return None
    if len(chain) == 2:
        base, attr = chain
        if attr == "sleep" and base in ("time", "asyncio"):
            return "sleep"
        if base == "random" and attr in _RANDOM and not seeded:
            return "random"
        if (base, attr) in _CLOCK:
            return "clock"
        if (base, attr) in _NETWORK:
            return "network"
    if chain == ("urllib", "request", "urlopen"):
        return "network"
    return None


def _nodes(body: list):
    stack = list(body)
    while stack:
        node = stack.pop()
        if isinstance(node, _FUNCS):
            continue
        yield node
        stack.extend(ast.iter_child_nodes(node))


def _tests(tree: ast.Module):
    for node in tree.body:
        if isinstance(node, _FUNCS) and node.name.startswith("test_"):
            yield node.name, node
        elif isinstance(node, ast.ClassDef):
            for item in node.body:
                if isinstance(item, _FUNCS) and item.name.startswith("test_"):
                    yield f"{node.name}.{item.name}", item


def flaky_signals(source: str) -> list:
    if not isinstance(source, str):
        raise TypeError("source must be a str")
    tree = ast.parse(source)
    found = []
    for name, func in _tests(tree):
        nodes = list(_nodes(func.body))
        seed_lines = [n.lineno for n in nodes if isinstance(n, ast.Call) and _attr_chain(n.func) == ("random", "seed")]
        for node in nodes:
            if isinstance(node, ast.Call):
                seeded = any(line < node.lineno for line in seed_lines)
                signal = _signal(node, seeded)
                if signal:
                    found.append((node.lineno, name, signal))
            elif isinstance(node, (ast.For, ast.AsyncFor)):
                it = node.iter
                if isinstance(it, ast.Set) or (isinstance(it, ast.Call) and isinstance(it.func, ast.Name) and it.func.id == "set"):
                    found.append((node.lineno, name, "order"))
    return sorted(found, key=lambda item: (item[0], item[2], item[1]))
