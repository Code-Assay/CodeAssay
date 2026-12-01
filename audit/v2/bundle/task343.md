# task343: Unused Function Detector

## Description

Implement unused_functions(source: str) -> list[tuple[int, str]]. Parse source with ast. Consider every module-level function definition (def or async def directly in the module body). A function is used when its name appears anywhere in the module outside its own definition as a Name node with Load context or as the attribute name in an Attribute node (to catch self.name style references), including inside other functions, classes, decorators of other definitions, default values, and comprehension bodies; references inside the function's own body, including recursive calls, do not count. Exclude from reporting: names that start and end with double underscores, names listed as string literals in a module-level assignment to __all__ whose value is a list or tuple literal, and functions that carry any decorator. Return (line of the def, name) for every remaining unused function, sorted by line. Invalid source raises SyntaxError; non-str source raises TypeError. Example: the module def a(): pass followed by def b(): return a() gives [(2, 'b')], and adding the line __all__ = ['b'] gives [].

## Reference solution (src/solution.py)

```python
import ast

_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)


def _exported(tree: ast.Module) -> set:
    names = set()
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "__all__" for t in node.targets):
            if isinstance(node.value, (ast.List, ast.Tuple)):
                names.update(e.value for e in node.value.elts if isinstance(e, ast.Constant) and isinstance(e.value, str))
    return names


def _references(node: ast.AST) -> set:
    refs = set()
    for child in ast.walk(node):
        if isinstance(child, ast.Name) and isinstance(child.ctx, ast.Load):
            refs.add(child.id)
        elif isinstance(child, ast.Attribute):
            refs.add(child.attr)
    return refs


def unused_functions(source: str) -> list:
    if not isinstance(source, str):
        raise TypeError("source must be a str")
    tree = ast.parse(source)
    exported = _exported(tree)
    candidates = [n for n in tree.body if isinstance(n, _FUNCS)]
    result = []
    for func in candidates:
        name = func.name
        if name.startswith("__") and name.endswith("__") or name in exported or func.decorator_list:
            continue
        refs = set()
        for node in tree.body:
            if node is func:
                continue
            refs |= _references(node)
        if name not in refs:
            result.append((func.lineno, name))
    return sorted(result)
```

## Full test suite (tests/test_solution.py)

```python
import textwrap

import pytest

from src.solution import unused_functions


def check(text):
    return unused_functions(textwrap.dedent(text).lstrip("\n"))


def test_worked_examples():
    assert unused_functions("def a(): pass\ndef b(): return a()\n") == [(2, "b")]
    assert unused_functions("def a(): pass\ndef b(): return a()\n__all__ = ['b']\n") == []


def test_all_used_functions():
    assert check("""
    def a():
        return 1
    def b():
        return a()
    print(b())
    """) == []


def test_invalid_source_and_non_str():
    with pytest.raises(SyntaxError):
        unused_functions("def (")
    with pytest.raises(TypeError):
        unused_functions(None)


def test_recursion_only_counts_as_unused():
    assert check("""
    def fact(n):
        return 1 if n < 2 else n * fact(n - 1)
    """) == [(1, "fact")]


def test_dunder_and_decorated_functions_are_excluded():
    assert check("""
    def __getattr__(name):
        pass
    @app.route("/")
    def view():
        pass
    def helper():
        pass
    """) == [(6, "helper")]


def test_attribute_and_decorator_references_count():
    assert check("""
    def handler():
        pass
    def deco(fn):
        return fn
    class K:
        def m(self):
            return self.handler()
    @deco
    def other():
        pass
    """) == []


def test_reference_in_default_value_and_comprehension():
    assert check("""
    def make():
        return 1
    def f(x=make()):
        return x
    def g():
        return 0
    values = [g() for _ in range(2)]
    """) == [(3, "f")]


def test_all_tuple_and_non_literal_all():
    assert check("""
    __all__ = ('x',)
    def x():
        pass
    def y():
        pass
    """) == [(4, "y")]
    assert check("""
    names = ['x']
    __all__ = names
    def x():
        pass
    """) == [(3, "x")]


def test_nested_functions_are_not_candidates():
    assert check("""
    def outer():
        def inner():
            pass
        return 1
    """) == [(1, "outer")]


def test_async_functions_and_store_context_does_not_count():
    assert check("""
    async def fetch():
        pass
    def compute():
        pass
    compute = 5
    """) == [(1, "fetch"), (3, "compute")]


def test_empty_module_and_sorted_output():
    assert unused_functions("") == []
    assert check("""
    def z():
        pass
    def a():
        pass
    """) == [(1, "z"), (3, "a")]


def test_dunder_only_at_both_ends_is_skipped_and_all_with_names_is_tolerated():
    source = (
        "__all__ = [exported_name, 'kept']\n"
        "def __helper():\n"
        "    pass\n"
        "def helper__():\n"
        "    pass\n"
        "def __init__():\n"
        "    pass\n"
        "def kept():\n"
        "    pass\n"
    )
    assert unused_functions(source) == [(2, "__helper"), (4, "helper__")]
```
