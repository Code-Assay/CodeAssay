# task333: Boolean Trap Detector

## Description

Implement boolean_traps(source: str, allow: frozenset[str] = frozenset()) -> list[tuple[int, str, int]] and boolean_parameters(source: str) -> list[tuple[int, str, str]]. Parse source with ast and walk every call at any depth. boolean_traps reports (line, callee, position) for every positional argument that is the literal True or False, where position is the 0-based index among the positional arguments and callee is the dotted name of the called expression when it is a name or a chain of attribute accesses on a name ('func', 'obj.method', 'a.b.c') and the text '<expr>' otherwise; calls whose callee text is in allow are skipped; keyword arguments are never reported. boolean_parameters reports (line, function, parameter) for every function or method definition anywhere in the module, including inside if, for, while, try, and with blocks (qualified as Class.method or outer.inner) with a positional parameter (positional-only or normal, not keyword-only) whose default is the literal True or False. Both lists are sorted by line, then by position or parameter order; boolean_traps entries with the same line and position are ordered by callee text. Invalid source raises SyntaxError; non-str source raises TypeError. Example: 'set_visible(True)' on line 3 gives [(3, 'set_visible', 0)], 'w.draw(1, False, flag=True)' on line 4 gives [(4, 'w.draw', 1)], and 'def f(a, verbose=False, *, strict=True):' on line 1 gives boolean_parameters == [(1, 'f', 'verbose')].

## Reference solution (src/solution.py)

```python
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
```

## Full test suite (tests/test_solution.py)

```python
import textwrap

import pytest

from src.solution import boolean_parameters, boolean_traps


def test_worked_examples():
    src = "x = 1\ny = 2\nset_visible(True)\nw.draw(1, False, flag=True)\n"
    assert boolean_traps(src) == [(3, "set_visible", 0), (4, "w.draw", 1)]
    assert boolean_parameters("def f(a, verbose=False, *, strict=True):\n    pass\n") == [(1, "f", "verbose")]


def test_keyword_bool_arguments_are_fine():
    assert boolean_traps("f(flag=True, other=False)\n") == []


def test_invalid_source_and_non_str():
    with pytest.raises(SyntaxError):
        boolean_traps("f(")
    with pytest.raises(TypeError):
        boolean_parameters(123)


def test_allow_list_skips_named_callees():
    src = "log(True)\nobj.set(False)\n"
    assert boolean_traps(src, allow=frozenset({"log"})) == [(2, "obj.set", 0)]
    assert boolean_traps(src, allow=frozenset({"log", "obj.set"})) == []


def test_dotted_chain_and_expression_callee():
    src = "a.b.c(True)\nfuncs[0](False)\n(lambda x: x)(True)\n"
    assert boolean_traps(src) == [(1, "a.b.c", 0), (2, "<expr>", 0), (3, "<expr>", 0)]


def test_non_bool_constants_are_not_traps():
    assert boolean_traps("f(1, 0, None, 'True')\n") == []


def test_nested_calls_and_multiple_positions():
    src = "outer(inner(True), False, True)\n"
    assert boolean_traps(src) == [(1, "inner", 0), (1, "outer", 1), (1, "outer", 2)]


def test_parameters_in_methods_and_nested_functions():
    src = textwrap.dedent("""
    class C:
        def m(self, x, fast=True):
            def helper(y=False, /):
                pass
    """)
    assert boolean_parameters(src) == [(3, "C.m", "fast"), (4, "C.m.helper", "y")]


def test_keyword_only_bool_defaults_are_not_reported():
    assert boolean_parameters("def f(*, a=True, b=False):\n    pass\n") == []
    assert boolean_parameters("def g(a=1, b=None):\n    pass\n") == []


def test_calls_inside_nested_scopes_are_scanned():
    src = textwrap.dedent("""
    def f():
        class K:
            def m(self):
                return toggle(True)
    """)
    assert boolean_traps(src) == [(5, "toggle", 0)]


def test_empty_module():
    assert boolean_traps("") == []
    assert boolean_parameters("") == []


def test_sorting_by_line_then_position():
    src = "b(True, True)\na(False)\n"
    assert boolean_traps(src) == [(1, "b", 0), (1, "b", 1), (2, "a", 0)]


def test_traps_on_one_line_are_ordered_by_callee_and_parameters_by_line():
    source = "x = g(True) or f(True)\n"
    assert boolean_traps(source) == [(1, "f", 0), (1, "g", 0)]
    source = (
        "def zeta(a, flag=True):\n"
        "    pass\n"
        "def alpha(b, flag=False):\n"
        "    pass\n"
    )
    assert boolean_parameters(source) == [(1, "zeta", "flag"), (3, "alpha", "flag")]


def test_parameters_of_definitions_inside_control_flow_blocks():
    src = (
        "if True:\n"
        "    def f(flag=False):\n"
        "        pass\n"
        "class C:\n"
        "    try:\n"
        "        def m(self, on=True):\n"
        "            pass\n"
        "    except Exception:\n"
        "        pass\n"
    )
    assert boolean_parameters(src) == [(2, "f", "flag"), (6, "C.m", "on")]


def test_same_line_and_position_traps_are_ordered_by_callee():
    assert boolean_traps("b(True); a(True); c.d(True)\n") == [(1, "a", 0), (1, "b", 0), (1, "c.d", 0)]
```
