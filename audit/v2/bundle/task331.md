# task331: Debug Leftover Detector

## Description

Implement debug_leftovers(source: str) -> list[tuple[int, str]] and has_debug_leftovers(source: str) -> bool. Parse source with ast and walk every node, including nested functions, classes, and methods. Report (line, kind) for: a call whose callee is the name print (kind 'print'), except when the call passes a keyword argument file whose value is the attribute sys.stderr; a call to the name breakpoint (kind 'breakpoint'); a call to the attribute set_trace on the name pdb or ipdb (kind 'set_trace'); an import statement (import or from-import) that imports the module pdb or ipdb, including dotted forms like pdb.something and aliases (kind 'import'). The list is sorted by line and then by kind. Invalid source raises SyntaxError; non-str source raises TypeError. has_debug_leftovers returns whether the list is non-empty. Example: a module whose three lines are import pdb, print(1), and pdb.set_trace() gives [(1, 'import'), (2, 'print'), (3, 'set_trace')], and a module whose only statement is print('x', file=sys.stderr) gives [].

## Reference solution (src/solution.py)

```python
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
```

## Full test suite (tests/test_solution.py)

```python
import textwrap

import pytest

from src.solution import debug_leftovers, has_debug_leftovers


def test_worked_examples():
    assert debug_leftovers("import pdb\nprint(1)\npdb.set_trace()\n") == [(1, "import"), (2, "print"), (3, "set_trace")]
    assert debug_leftovers("import sys\nprint('x', file=sys.stderr)\n") == []


def test_clean_module_has_nothing():
    src = "def f(x):\n    return x + 1\n"
    assert debug_leftovers(src) == []
    assert has_debug_leftovers(src) is False


def test_invalid_source_and_non_str():
    with pytest.raises(SyntaxError):
        debug_leftovers("print(")
    with pytest.raises(TypeError):
        debug_leftovers(b"print(1)")


def test_nested_scopes_are_scanned():
    src = textwrap.dedent("""
    class A:
        def m(self):
            def inner():
                breakpoint()
            print("debug")
    """)
    assert debug_leftovers(src) == [(5, "breakpoint"), (6, "print")]


def test_print_to_other_file_targets_is_reported():
    src = "import sys\nprint('a', file=sys.stdout)\nprint('b', file=open('x', 'w'))\n"
    assert debug_leftovers(src) == [(2, "print"), (3, "print")]


def test_import_forms():
    src = "import pdb as debugger\nfrom ipdb import set_trace\nimport pdb.custom\nfrom os import path\n"
    assert debug_leftovers(src) == [(1, "import"), (2, "import"), (3, "import")]


def test_set_trace_only_on_debug_modules():
    src = "import pdb\nx.set_trace()\npdb.set_trace()\nipdb.set_trace()\n"
    assert debug_leftovers(src) == [(1, "import"), (3, "set_trace"), (4, "set_trace")]


def test_same_line_entries_sorted_by_kind():
    src = "import pdb; print(1); pdb.set_trace(); breakpoint()\n"
    assert debug_leftovers(src) == [(1, "breakpoint"), (1, "import"), (1, "print"), (1, "set_trace")]


def test_has_debug_leftovers_true():
    assert has_debug_leftovers("breakpoint()\n") is True


def test_method_named_print_on_object_is_not_reported():
    assert debug_leftovers("logger.print('x')\nobj.breakpoint()\n") == []


def test_print_inside_expression_and_multiline_call():
    src = "value = (print(1) or 2)\nprint(\n    'a',\n)\n"
    assert debug_leftovers(src) == [(1, "print"), (2, "print")]
```
