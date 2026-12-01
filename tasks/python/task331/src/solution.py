import ast

DEBUG_MODULES = {"pdb", "ipdb"}


def _is_stderr(node: ast.expr) -> bool:
    return (isinstance(node, ast.Attribute) and node.attr == "stderr"
            and isinstance(node.value, ast.Name) and node.value.id == "sys")


def _call_kind(node: ast.Call):
    func = node.func
    if isinstance(func, ast.Name):
        if func.id == "print":
            if any(kw.arg == "file" and _is_stderr(kw.value) for kw in node.keywords):
                return None
            return "print"
        if func.id == "breakpoint":
            return "breakpoint"
    if (isinstance(func, ast.Attribute) and func.attr == "set_trace"
            and isinstance(func.value, ast.Name) and func.value.id in DEBUG_MODULES):
        return "set_trace"
    return None


def _import_is_debug(node) -> bool:
    if isinstance(node, ast.Import):
        return any(alias.name.split(".")[0] in DEBUG_MODULES for alias in node.names)
    if isinstance(node, ast.ImportFrom):
        return bool(node.module) and node.module.split(".")[0] in DEBUG_MODULES
    return False


def debug_leftovers(source: str) -> list:
    if not isinstance(source, str):
        raise TypeError("source must be a str")
    tree = ast.parse(source)
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            kind = _call_kind(node)
            if kind:
                found.append((node.lineno, kind))
        elif isinstance(node, (ast.Import, ast.ImportFrom)) and _import_is_debug(node):
            found.append((node.lineno, "import"))
    return sorted(found)


def has_debug_leftovers(source: str) -> bool:
    return bool(debug_leftovers(source))
