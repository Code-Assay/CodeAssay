# task336: String Concatenation in Loop Detector

## Description

Implement string_concat_in_loops(source: str) -> list[tuple[int, str]]. Parse source with ast. Analyze the module body and every function body separately as a scope. Walk each scope's statements in order and track, for each simple name, whether its most recent binding in that scope was a string value: a string literal, an f-string, a str(...) call, or an augmented or plain assignment that keeps a name already tracked as a string (name += something or name = name + something); any other binding marks the name as not a string, including a name inside a tuple, list, or starred target, a with-as target, and an except-as target; a chained assignment such as a = b = '' binds every name to the same value. Inside a for or while loop body (including nested if, with, try blocks, but not nested function or class definitions), report (line, name) for an augmented assignment name += expr and for a plain assignment whose target is name and whose value is a BinOp with operator Add whose left operand is the same name, whenever name is currently tracked as a string at that point. A name rebound inside the loop to a non-string value stops being reported until it is rebound to a string. The blocks of a compound statement are walked in source order with one shared tracking state; for a try statement that is the body, then each except handler, then else, then finally. Results are sorted by line then name. Invalid source raises SyntaxError; non-str source raises TypeError. Example: the module s = '' then for x in xs: s += x gives [(3, 's')], and the module n = 0 then for x in xs: n += 1 gives [].

## Reference solution (src/solution.py)

```python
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
```

## Full test suite (tests/test_solution.py)

```python
import textwrap

import pytest

from src.solution import string_concat_in_loops


def check(text):
    return string_concat_in_loops(textwrap.dedent(text).lstrip("\n"))


def test_worked_examples():
    assert string_concat_in_loops("s = ''\nfor x in xs:\n    s += x\n") == [(3, "s")]
    assert string_concat_in_loops("n = 0\nfor x in xs:\n    n += 1\n") == []


def test_plain_self_assignment_form():
    assert check("""
    s = "a"
    while cond:
        s = s + "b"
    """) == [(3, "s")]


def test_invalid_source_and_non_str():
    with pytest.raises(SyntaxError):
        string_concat_in_loops("for")
    with pytest.raises(TypeError):
        string_concat_in_loops(None)


def test_fstring_and_str_call_initializers():
    assert check("""
    a = f"{1}"
    b = str(2)
    for _ in r:
        a += "x"
        b += "y"
    """) == [(4, "a"), (5, "b")]


def test_rebound_to_non_string_inside_loop_stops_reporting():
    assert check("""
    s = ""
    for x in xs:
        s = 0
        s += x
    """) == []


def test_concatenation_outside_loops_is_not_reported():
    assert check("""
    s = ""
    s += "a"
    s = s + "b"
    """) == []


def test_function_scope_is_independent_of_module_scope():
    assert check("""
    s = ""
    def f():
        s = 0
        for x in xs:
            s += x
    def g():
        t = "start"
        for x in xs:
            t += x
    """) == [(9, "t")]


def test_nested_function_inside_loop_is_not_scanned():
    assert check("""
    s = ""
    for x in xs:
        def inner():
            s = ""
            s += "a"
        s += "b"
    """) == [(6, "s")]


def test_nested_blocks_inside_loop_are_scanned():
    assert check("""
    s = ""
    for x in xs:
        if x:
            try:
                s += x
            except ValueError:
                s = s + "!"
        else:
            with lock:
                s += "z"
    """) == [(5, "s"), (7, "s"), (10, "s")]


def test_loop_target_rebinding_and_other_operators():
    assert check("""
    s = ""
    for s in items:
        s += "a"
    t = ""
    for x in xs:
        t *= 2
        t += "q"
    """) == []


def test_string_rebinding_inside_loop_resumes_reporting():
    assert check("""
    s = ""
    for x in xs:
        s = 0
        s += 1
        s = "again"
        s += x
    """) == [(6, "s")]


def test_empty_module_and_sorted_output():
    assert string_concat_in_loops("") == []
    assert check("""
    b = ""
    a = ""
    while True:
        b += "1"
        a += "2"
    """) == [(4, "b"), (5, "a")]


def test_annotated_initializers_and_tuple_loop_targets():
    assert check("""
    s: str = ""
    n: int = 0
    t: str
    for a, b in pairs:
        s += a
        n += 1
    for s, x in pairs:
        s += x
    """) == [(5, "s")]


def test_annotated_rebinding_changes_string_tracking():
    source = (
        "s: str = 'a'\n"
        "t: str\n"
        "u = 'x'\n"
        "u: int = 5\n"
        "for i in range(3):\n"
        "    s += 'b'\n"
        "    u += 1\n"
    )
    assert string_concat_in_loops(source) == [(6, "s")]


def test_statements_after_a_loop_are_still_analyzed():
    source = (
        "a = 'x'\n"
        "b = 'y'\n"
        "for i in range(2):\n"
        "    a += 'z'\n"
        "while False:\n"
        "    b += 'w'\n"
        "c = ''\n"
        "for j in range(2):\n"
        "    c = c + 'q'\n"
    )
    assert string_concat_in_loops(source) == [(4, "a"), (6, "b"), (9, "c")]


def test_tuple_with_as_and_except_as_targets_rebind_names():
    assert check("""
    s = ""
    t = ""
    u = ""
    v = w = ""
    for x in xs:
        s, y = (0, 1)
        s += 1
        with open("f") as t:
            pass
        t += "a"
        try:
            pass
        except ValueError as u:
            pass
        u += "b"
        v += "c"
        w += "d"
    """) == [(16, "v"), (17, "w")]


def test_try_blocks_are_walked_in_source_order():
    assert check("""
    s = ""
    for x in xs:
        try:
            s += "a"
        except ValueError:
            s = 0
        else:
            s += "b"
        finally:
            s += "c"
    """) == [(4, "s")]
```
