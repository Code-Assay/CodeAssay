# task335: Global and Nonlocal Usage Report

## Description

Implement global_usage(source: str) -> dict with keys 'declarations', 'writes', and 'reads'. Parse source with ast. Module-level names are the names bound at the top level of the module by assignment (including augmented and annotated assignment with a value, tuple targets, and for-loop targets), by def or class statements, and by imports (the bound alias). Statements nested inside a module-level if, for, while, try, or with block do not bind module-level names. declarations lists (line, 'global' or 'nonlocal', name) for every global and nonlocal statement anywhere in the module, one entry per name, sorted by line then name. writes is the sorted list of module-level names that are assigned inside a function body (in nested blocks at any depth, but not in a nested function or class) that also holds a global declaration of that name; a declaration in one function never applies to another function. reads is the sorted list of module-level names that are loaded (ast.Load) inside a function body without being bound in that function: a name counts as bound in a function when it is a parameter, is assigned or used as a loop or with-as or except-as target, is defined as a nested function or class, is imported, or is declared global or nonlocal there. Builtin names and names that are not module-level are never listed in reads. Names inside nested functions are analyzed for the nested function's own bindings. Comprehension targets and lambda parameters bind only inside that comprehension or lambda: they do not count as bound in the function, and a name loaded inside a comprehension or lambda is a read of the function unless it is such a target or parameter. Invalid source raises SyntaxError; non-str source raises TypeError. Example: the module x = 1, def f(): global x; x = 2, def g(): return x gives {'declarations': [(3, 'global', 'x')], 'writes': ['x'], 'reads': ['x']}.

## Reference solution (src/solution.py)

```python
import ast

_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)


def _targets(node: ast.expr):
    if isinstance(node, ast.Name):
        yield node.id
    elif isinstance(node, (ast.Tuple, ast.List)):
        for elt in node.elts:
            yield from _targets(elt)
    elif isinstance(node, ast.Starred):
        yield from _targets(node.value)


def _module_names(tree: ast.Module) -> set:
    names = set()
    for node in tree.body:
        if isinstance(node, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            if isinstance(node, ast.AnnAssign) and node.value is None:
                continue
            for t in targets:
                names.update(_targets(t))
        elif isinstance(node, (ast.For, ast.AsyncFor)):
            names.update(_targets(node.target))
        elif isinstance(node, _FUNCS + (ast.ClassDef,)):
            names.add(node.name)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                names.add((alias.asname or alias.name).split(".")[0])
    return names


_COMPS = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)


def _arg_names(args: ast.arguments) -> set:
    names = {a.arg for a in args.posonlyargs + args.args + args.kwonlyargs}
    for extra in (args.vararg, args.kwarg):
        if extra:
            names.add(extra.arg)
    return names


def _own_nodes(func):
    """Nodes of a function body, not descending into nested functions, classes, lambdas, or comprehensions."""
    stack = list(func.body)
    while stack:
        node = stack.pop()
        if isinstance(node, _FUNCS + (ast.ClassDef, ast.Lambda) + _COMPS):
            continue
        yield node
        stack.extend(ast.iter_child_nodes(node))


def _bound_in(func) -> set:
    """Names bound inside a function body, excluding nested scopes."""
    bound = _arg_names(func.args)
    stack = list(func.body)
    while stack:
        node = stack.pop()
        if isinstance(node, _FUNCS + (ast.ClassDef,)):
            bound.add(node.name)
            continue
        if isinstance(node, (ast.Lambda,) + _COMPS):
            continue
        if isinstance(node, (ast.Global, ast.Nonlocal)):
            bound.update(node.names)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            bound.add(node.id)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            bound.update((a.asname or a.name).split(".")[0] for a in node.names)
        elif isinstance(node, ast.ExceptHandler) and node.name:
            bound.add(node.name)
        stack.extend(ast.iter_child_nodes(node))
    return bound


def _loads_in(func) -> set:
    loads = set()
    stack = [(node, frozenset()) for node in func.body]
    while stack:
        node, shadow = stack.pop()
        if isinstance(node, _FUNCS + (ast.ClassDef,)):
            continue
        if isinstance(node, ast.Lambda):
            shadow = shadow | _arg_names(node.args)
        elif isinstance(node, _COMPS):
            shadow = shadow | {name for gen in node.generators for name in _targets(gen.target)}
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id not in shadow:
            loads.add(node.id)
        stack.extend((child, shadow) for child in ast.iter_child_nodes(node))
    return loads


def global_usage(source: str) -> dict:
    if not isinstance(source, str):
        raise TypeError("source must be a str")
    tree = ast.parse(source)
    module_names = _module_names(tree)
    declarations, writes, reads = [], set(), set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Global, ast.Nonlocal)):
            kind = "global" if isinstance(node, ast.Global) else "nonlocal"
            declarations.extend((node.lineno, kind, name) for name in node.names)
    for func in [n for n in ast.walk(tree) if isinstance(n, _FUNCS)]:
        own = list(_own_nodes(func))
        globals_here = {name for stmt in own if isinstance(stmt, ast.Global) for name in stmt.names}
        for node in own:
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store) and node.id in globals_here and node.id in module_names:
                writes.add(node.id)
        bound = _bound_in(func)
        reads.update(name for name in _loads_in(func) if name in module_names and name not in bound)
    return {"declarations": sorted(declarations), "writes": sorted(writes), "reads": sorted(reads)}
```

## Full test suite (tests/test_solution.py)

```python
import textwrap

import pytest

from src.solution import global_usage


def report(text):
    return global_usage(textwrap.dedent(text).lstrip("\n"))


def test_worked_example():
    src = "x = 1\ndef f():\n    global x\n    x = 2\ndef g():\n    return x\n"
    assert global_usage(src) == {"declarations": [(3, "global", "x")], "writes": ["x"], "reads": ["x"]}


def test_local_shadow_is_not_a_read():
    src = "x = 1\ndef f():\n    x = 5\n    return x\n"
    assert global_usage(src) == {"declarations": [], "writes": [], "reads": []}


def test_invalid_source_and_non_str():
    with pytest.raises(SyntaxError):
        global_usage("def f(:")
    with pytest.raises(TypeError):
        global_usage(None)


def test_builtins_and_unknown_names_are_not_reads():
    src = "def f():\n    return len(undefined_name)\n"
    assert global_usage(src)["reads"] == []


def test_nonlocal_declarations_and_nested_functions():
    src = """
    counter = 0
    def outer():
        total = 0
        def inner():
            nonlocal total
            total += 1
            return counter
        return inner
    """
    result = report(src)
    assert result["declarations"] == [(5, "nonlocal", "total")]
    assert result["writes"] == []
    assert result["reads"] == ["counter"]


def test_write_without_global_declaration_is_not_a_write():
    src = "x = 1\ndef f():\n    x = 2\n"
    assert global_usage(src)["writes"] == []


def test_module_names_from_imports_defs_loops_and_tuples():
    src = """
    import os
    from json import dumps as dump_it
    a, b = 1, 2
    for i in range(3):
        pass
    class K:
        pass
    def helper():
        pass
    def f():
        return os, dump_it, a, b, i, K, helper
    """
    assert report(src)["reads"] == ["K", "a", "b", "dump_it", "helper", "i", "os"]


def test_parameters_loop_targets_and_with_as_bind_locally():
    src = """
    x = y = z = w = 1
    def f(x):
        for y in []:
            pass
        with open('f') as z:
            pass
        try:
            pass
        except Exception as w:
            pass
        return x + y + z + w
    """
    assert report(src)["reads"] == []


def test_declarations_sorted_by_line_then_name():
    src = "a = b = 0\ndef f():\n    global b, a\n    a = b = 1\n"
    assert global_usage(src) == {"declarations": [(3, "global", "a"), (3, "global", "b")], "writes": ["a", "b"], "reads": []}


def test_global_declared_name_that_is_not_module_level_is_not_a_write():
    src = "def f():\n    global fresh\n    fresh = 1\n"
    result = global_usage(src)
    assert result["declarations"] == [(2, "global", "fresh")]
    assert result["writes"] == []


def test_empty_module():
    assert global_usage("") == {"declarations": [], "writes": [], "reads": []}


def test_augmented_and_annotated_module_assignments_count():
    src = "n: int = 0\nm += 1\ndef f():\n    return n + m\n"
    assert global_usage(src)["reads"] == ["m", "n"]


def test_starred_targets_bare_annotations_varargs_and_local_imports():
    src = """
    first, *rest = [1, 2, 3]
    later: int
    def f(*args, **kwargs):
        import os
        return args, kwargs, os, rest, first
    def g():
        return later
    """
    result = report(src)
    assert result["reads"] == ["first", "rest"]
    assert result["writes"] == [] and result["declarations"] == []


def test_bare_annotations_and_nested_definitions_do_not_stop_the_scan():
    source = (
        "x: int\n"
        "y = 1\n"
        "z = 2\n"
        "def f():\n"
        "    y = 5\n"
        "    def inner():\n"
        "        pass\n"
        "    return y\n"
        "def g():\n"
        "    print(z)\n"
        "    class Inner:\n"
        "        pass\n"
    )
    result = global_usage(source)
    assert result["reads"] == ["z"]
    assert result["writes"] == []


def test_global_in_one_nested_function_does_not_apply_to_another():
    src = "x = 1\ndef outer():\n    def a():\n        global x\n    def b():\n        x = 2\n"
    assert global_usage(src)["writes"] == []
    assert global_usage(src + "    def c():\n        global x\n        x = 3\n")["writes"] == ["x"]


def test_comprehension_targets_and_lambda_parameters_bind_only_locally():
    src = (
        "x = 1\n"
        "y = 2\n"
        "def f():\n"
        "    a = [x for x in range(3)]\n"
        "    g = lambda y: y + 1\n"
        "    return x\n"
        "def h():\n"
        "    return [y for _ in range(2)]\n"
    )
    assert global_usage(src)["reads"] == ["x", "y"]
    assert global_usage("x = 1\ndef f():\n    return [x for x in range(3)]\n")["reads"] == []


def test_names_bound_inside_module_level_blocks_are_not_module_level():
    src = (
        "if True:\n"
        "    z = 1\n"
        "try:\n"
        "    import os\n"
        "except ImportError:\n"
        "    os = None\n"
        "for i in range(2):\n"
        "    w = i\n"
        "def f():\n"
        "    return z, os, w, i\n"
    )
    assert global_usage(src)["reads"] == ["i"]
```
