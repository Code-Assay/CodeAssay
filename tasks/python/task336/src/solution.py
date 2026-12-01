import ast

_SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
_LOOPS = (ast.For, ast.AsyncFor, ast.While)
_TRIES = (ast.Try, getattr(ast, "TryStar", ast.Try))


def _is_string_value(node: ast.expr, strings: set) -> bool:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return True
    if isinstance(node, ast.JoinedStr):
        return True
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "str":
        return True
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add) and isinstance(node.left, ast.Name):
        return node.left.id in strings
    return False


def _walk(body: list, strings: set, in_loop: bool, found: list) -> None:
    for stmt in body:
        if isinstance(stmt, _SCOPES):
            continue
        if isinstance(stmt, ast.AugAssign) and isinstance(stmt.target, ast.Name):
            name = stmt.target.id
            if name in strings:
                if in_loop and isinstance(stmt.op, ast.Add):
                    found.append((stmt.lineno, name))
                if not isinstance(stmt.op, ast.Add):
                    strings.discard(name)
            continue
        if isinstance(stmt, ast.Assign):
            value = stmt.value
            for target in stmt.targets:
                if not isinstance(target, ast.Name):
                    for name in _names(target):
                        strings.discard(name)
                    continue
                name = target.id
                self_concat = (isinstance(value, ast.BinOp) and isinstance(value.op, ast.Add)
                               and isinstance(value.left, ast.Name) and value.left.id == name)
                if in_loop and self_concat and name in strings:
                    found.append((stmt.lineno, name))
                if _is_string_value(value, strings):
                    strings.add(name)
                else:
                    strings.discard(name)
            continue
        if isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
            if stmt.value is not None and _is_string_value(stmt.value, strings):
                strings.add(stmt.target.id)
            elif stmt.value is not None:
                strings.discard(stmt.target.id)
            continue
        if isinstance(stmt, _LOOPS):
            if isinstance(stmt, (ast.For, ast.AsyncFor)):
                for name in _names(stmt.target):
                    strings.discard(name)
            _walk(stmt.body, strings, True, found)
            _walk(stmt.orelse, strings, in_loop, found)
            continue
        if isinstance(stmt, (ast.With, ast.AsyncWith)):
            for item in stmt.items:
                if item.optional_vars is not None:
                    for name in _names(item.optional_vars):
                        strings.discard(name)
            _walk(stmt.body, strings, in_loop, found)
            continue
        if isinstance(stmt, _TRIES):
            _walk(stmt.body, strings, in_loop, found)
            for handler in stmt.handlers:
                if handler.name:
                    strings.discard(handler.name)
                _walk(handler.body, strings, in_loop, found)
            _walk(stmt.orelse, strings, in_loop, found)
            _walk(stmt.finalbody, strings, in_loop, found)
            continue
        for field in ("body", "orelse"):
            children = getattr(stmt, field, None)
            if isinstance(children, list):
                inner = [c for c in children if isinstance(c, ast.stmt)]
                if inner:
                    _walk(inner, strings, in_loop, found)
                for handler in [c for c in children if isinstance(c, ast.ExceptHandler)]:
                    _walk(handler.body, strings, in_loop, found)


def _names(target: ast.expr):
    if isinstance(target, ast.Name):
        yield target.id
    elif isinstance(target, (ast.Tuple, ast.List)):
        for elt in target.elts:
            yield from _names(elt)
    elif isinstance(target, ast.Starred):
        yield from _names(target.value)


def string_concat_in_loops(source: str) -> list:
    if not isinstance(source, str):
        raise TypeError("source must be a str")
    tree = ast.parse(source)
    found: list = []
    _walk(tree.body, set(), False, found)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            _walk(node.body, set(), False, found)
    return sorted(set(found))
