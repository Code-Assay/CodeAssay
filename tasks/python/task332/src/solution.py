import ast
import re

_ENTRY = re.compile(r"^\*{0,2}([A-Za-z_][A-Za-z0-9_]*)(?:\s*\([^)]*\))?:")


def _documented(docstring: str) -> list:
    lines = docstring.splitlines()
    names: list = []
    for index, line in enumerate(lines):
        if line.strip() in ("Args:", "Arguments:"):
            base = len(line) - len(line.lstrip())
            for entry in lines[index + 1:]:
                if not entry.strip() or len(entry) - len(entry.lstrip()) <= base:
                    break
                m = _ENTRY.match(entry.strip())
                if m:
                    names.append(m.group(1))
            return names
    return names


def _signature(func, is_method: bool) -> list:
    a = func.args
    names = [p.arg for p in a.posonlyargs + a.args]
    if is_method and names and names[0] in ("self", "cls"):
        names = names[1:]
    if a.vararg:
        names.append(a.vararg.arg)
    names += [p.arg for p in a.kwonlyargs]
    if a.kwarg:
        names.append(a.kwarg.arg)
    return [n for n in names if not n.startswith("_")]


def docstring_arg_issues(source: str) -> list:
    if not isinstance(source, str):
        raise TypeError("source must be a str")
    tree = ast.parse(source)
    issues: list = []

    def visit(body, prefix: str, in_class: bool) -> None:
        for node in body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                name = prefix + node.name
                doc = ast.get_docstring(node, clean=False)
                if doc is not None and any(l.strip() in ("Args:", "Arguments:") for l in doc.splitlines()):
                    documented = _documented(doc)
                    params = _signature(node, in_class)
                    for d in documented:
                        if d not in params:
                            issues.append(f"line {node.lineno}: {name} documents unknown argument {d}")
                    for p in params:
                        if p not in documented:
                            issues.append(f"line {node.lineno}: {name} is missing documentation for {p}")
                visit(node.body, name + ".", False)
            elif isinstance(node, ast.ClassDef):
                visit(node.body, prefix + node.name + ".", True)
            else:
                for child in ast.iter_child_nodes(node):
                    if isinstance(child, ast.stmt):
                        visit([child], prefix, in_class)
                    elif isinstance(getattr(child, "body", None), list):
                        visit(child.body, prefix, in_class)

    visit(tree.body, "", False)
    return issues
