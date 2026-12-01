from __future__ import annotations

import ast
import sys

_ORDER = {"stdlib": 0, "third-party": 1, "local": 2}


def _entries(tree: ast.Module) -> list[tuple[int, str]]:
    """(line, module) for each module-level import entry before the first other statement."""
    body = tree.body
    if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
            and isinstance(body[0].value.value, str):
        body = body[1:]
    found: list[tuple[int, str]] = []
    for stmt in body:
        if isinstance(stmt, ast.Import):
            found.extend((stmt.lineno, alias.name) for alias in stmt.names)
        elif isinstance(stmt, ast.ImportFrom):
            found.append((stmt.lineno, "." * stmt.level + (stmt.module or "")))
        else:
            break
    return found


def _group(module: str, local_prefixes: tuple[str, ...]) -> str:
    if module.startswith("."):
        return "local"
    for prefix in local_prefixes:
        if module == prefix or module.startswith(prefix + "."):
            return "local"
    if module.split(".")[0] in sys.stdlib_module_names:
        return "stdlib"
    return "third-party"


def import_order_issues(source: str, local_prefixes: tuple[str, ...] = ("src",)) -> list[str]:
    tree = ast.parse(source)
    issues: list[str] = []
    previous_group: str | None = None
    last_in_group: dict[str, str] = {}
    seen_non_future = False
    for line, module in _entries(tree):
        if module == "__future__":
            if seen_non_future:
                issues.append(f"line {line}: __future__ import not first")
            continue
        seen_non_future = True
        group = _group(module, local_prefixes)
        if previous_group is not None and _ORDER[group] < _ORDER[previous_group]:
            issues.append(f"line {line}: {module} is {group} but follows a {previous_group} import")
        last = last_in_group.get(group)
        if last is not None and module.lower() < last.lower():
            issues.append(f"line {line}: {module} is not sorted")
        previous_group = group
        last_in_group[group] = module
    return issues
