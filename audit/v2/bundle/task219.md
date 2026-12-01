# task219: Unused Local Variable Detector

## Description

unused_locals(source: str) -> dict[str, list[str]] parses a string of Python source with the ast module and returns a dict that maps the qualified name of every function that has at least one unused local to the sorted list of those local names; functions without unused locals are absent and an empty dict is returned for a module without any. Every def and async def is inspected, at module level, inside classes, and inside other functions, and the qualified name joins the enclosing class and function names with dots, giving 'C.m' for a method, 'outer.inner' for a nested function, and 'C.m.helper' for a function inside a method; keys are in the order of the def lines. A local of a function is a plain name bound directly in the function's own scope: a target of =, of an augmented assignment, or of an annotated assignment that has a value (an annotation without a value binds nothing), including names inside tuple, list, and starred unpacking targets, the target of a for or async for statement, the as name of a with item or an except handler, and the target of the walrus operator. Names bound inside a nested def, lambda, class, or comprehension belong to that nested scope and are not locals of the function. A local is read when a Name node with Load context of that name appears anywhere inside the function, including nested functions, lambdas, classes, and comprehensions, regardless of whether the read comes before or after the binding; the target of an augmented assignment such as x += 1 also counts as a read. These names are never reported: names starting with an underscore, names declared global or nonlocal in that function, and the function's own parameters. Invalid source raises SyntaxError (the exception from ast.parse propagates). Example: unused_locals('class C:\n    def m(self, xs):\n        total = 0\n        unused = 5\n        for i in xs:\n            total += 1\n        return total\n\ndef f():\n    a = 1\n    b = 2\n    return a\n') -> {'C.m': ['i', 'unused'], 'f': ['b']} because i and unused are never read in m, and b is never read in f.

## Reference solution (src/solution.py)

```python
from __future__ import annotations

import ast

_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)
_NESTED = _FUNCS + (ast.Lambda, ast.ClassDef, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)


def _target_names(target: ast.AST) -> list[str]:
    if isinstance(target, ast.Name):
        return [target.id]
    if isinstance(target, ast.Starred):
        return _target_names(target.value)
    if isinstance(target, (ast.Tuple, ast.List)):
        return [n for elt in target.elts for n in _target_names(elt)]
    return []


def _collect(node: ast.AST, writes: set[str], reads: set[str], declared: set[str], own: bool) -> None:
    """Walk a function; `own` is False once inside a nested scope (reads only)."""
    if own:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                writes.update(_target_names(t))
        elif isinstance(node, (ast.AugAssign, ast.NamedExpr, ast.For, ast.AsyncFor)):
            writes.update(_target_names(node.target))
        elif isinstance(node, ast.AnnAssign) and node.value is not None:
            writes.update(_target_names(node.target))
        elif isinstance(node, ast.withitem) and node.optional_vars is not None:
            writes.update(_target_names(node.optional_vars))
        elif isinstance(node, ast.ExceptHandler) and node.name:
            writes.add(node.name)
        elif isinstance(node, (ast.Global, ast.Nonlocal)):
            declared.update(node.names)
    if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
        reads.add(node.id)
    if isinstance(node, ast.AugAssign):
        # An augmented target is a read in any scope, nested ones included.
        reads.update(_target_names(node.target))
    for child in ast.iter_child_nodes(node):
        _collect(child, writes, reads, declared, own and not isinstance(child, _NESTED))


def _analyze(func: ast.AST) -> list[str]:
    writes: set[str] = set()
    reads: set[str] = set()
    declared: set[str] = set()
    for stmt in func.body:
        _collect(stmt, writes, reads, declared, not isinstance(stmt, _NESTED))
    args = func.args
    params = {a.arg for a in args.posonlyargs + args.args + args.kwonlyargs}
    params.update(a.arg for a in (args.vararg, args.kwarg) if a is not None)
    unused = writes - reads - declared - params
    return sorted(name for name in unused if not name.startswith("_"))


def _walk(stmts, prefix: str, out: dict[str, list[str]]) -> None:
    for node in stmts:
        if isinstance(node, _FUNCS + (ast.ClassDef,)):
            name = prefix + node.name
            if isinstance(node, _FUNCS):
                unused = _analyze(node)
                if unused:
                    out[name] = unused
            _walk(node.body, name + ".", out)
        else:
            _walk(ast.iter_child_nodes(node), prefix, out)


def unused_locals(source: str) -> dict[str, list[str]]:
    tree = ast.parse(source)
    result: dict[str, list[str]] = {}
    _walk(tree.body, "", result)
    return result
```

## Full test suite (tests/test_solution.py)

```python
from textwrap import dedent

import pytest

from src.solution import unused_locals


def test_example_from_description():
    src = (
        "class C:\n    def m(self, xs):\n        total = 0\n        unused = 5\n"
        "        for i in xs:\n            total += 1\n        return total\n\n"
        "def f():\n    a = 1\n    b = 2\n    return a\n"
    )
    assert unused_locals(src) == {"C.m": ["i", "unused"], "f": ["b"]}


def test_single_function_with_one_unused_local():
    assert unused_locals("def f():\n    x = 1\n    y = 2\n    return x\n") == {"f": ["y"]}
    assert unused_locals("def f():\n    x = 1\n    return x\n") == {}


def test_empty_module_and_empty_function():
    assert unused_locals("") == {}
    assert unused_locals("def f():\n    pass\n") == {}


def test_underscore_global_nonlocal_and_parameters_ignored():
    src = dedent(
        """
        def f(a, b=1, *args, **kw):
            _tmp = 1
            __x = 2
            global counter
            counter = 3
            a = 4
            def g():
                nonlocal a
                a = 5
                h = 6
            return g
        """
    )
    assert unused_locals(src) == {"f.g": ["h"]}


def test_augmented_assignment_counts_as_read():
    assert unused_locals("def f():\n    x = 0\n    x += 1\n") == {}
    assert unused_locals("def f():\n    x += 1\n") == {}
    assert unused_locals("def f():\n    x: int = 0\n    y: int\n") == {"f": ["x"]}


def test_loop_targets():
    src = dedent(
        """
        def f(xs):
            for i in xs:
                print(i)
            for j in xs:
                pass
            for k, (m, n) in xs:
                print(k, n)
            async for q in xs:
                pass
        """
    )
    assert unused_locals(src) == {"f": ["j", "m", "q"]}


def test_reads_in_nested_scopes_count_and_nested_functions_reported_separately():
    src = dedent(
        """
        def outer():
            x = 1
            y = 2
            z = 3
            def inner():
                w = 4
                return x
            f = lambda: y
            class K:
                attr = z
            return inner, f, K
        """
    )
    assert unused_locals(src) == {"outer.inner": ["w"]}


def test_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        unused_locals("def f(:\n    x = 1\n")


def test_indentation_error_raises_syntax_error():
    with pytest.raises(SyntaxError):
        unused_locals("def f():\nx = 1\n")


def test_comprehension_and_lambda_bindings_are_not_locals():
    src = dedent(
        """
        def f(xs):
            limit = 3
            a = [i for i in xs if i < limit]
            b = {k: v for k, v in xs}
            c = lambda p: p
            return a, b, c

        def g(xs):
            unused = 1
            return [j for j in xs]
        """
    )
    assert unused_locals(src) == {"g": ["unused"]}


def test_with_walrus_except_and_unpacking_targets():
    src = dedent(
        """
        def f(path, items):
            with open(path) as fh, open(path) as other:
                data = fh.read()
            try:
                pass
            except ValueError as err:
                pass
            if (n := len(items)) > 1:
                pass
            first, *rest = items
            return data, first
        """
    )
    assert unused_locals(src) == {"f": ["err", "n", "other", "rest"]}


def test_names_sorted_and_keys_in_def_order_with_nested_classes():
    src = dedent(
        """
        def zeta():
            b = 1
            a = 2

        class Outer:
            class Inner:
                def m(self):
                    q = 1

        def alpha():
            c = 3
        """
    )
    result = unused_locals(src)
    assert result == {"zeta": ["a", "b"], "Outer.Inner.m": ["q"], "alpha": ["c"]}
    assert list(result) == ["zeta", "Outer.Inner.m", "alpha"]


def test_read_before_write_counts_and_attribute_targets_are_not_locals():
    src = dedent(
        """
        def f(self):
            print(x)
            x = 1
            self.y = 2
            d["k"] = 3
            z = 4
        """
    )
    assert unused_locals(src) == {"f": ["z"]}


def test_augmented_assignment_in_nested_scope_counts_as_read_of_outer_local():
    src = dedent(
        """
        def outer():
            x = 0
            y = 0
            def inner():
                nonlocal x
                x += 1
            return inner
        """
    )
    assert unused_locals(src) == {"outer": ["y"]}
```
