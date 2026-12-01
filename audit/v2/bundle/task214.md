# task214: Magic Number Detector

## Description

magic_numbers(source: str, allowed: set[int | float] = {0, 1, -1, 2}) -> list[tuple[int, int, str]] parses a string of Python source with the ast module and returns a tuple (line, col, literal_text) for every numeric literal whose value is not in allowed, where line is the 1-based line, col is the 0-based column offset of the literal, and literal_text is the literal exactly as written in the source (so 0x1F stays '0x1F' and 1_000 stays '1_000'). A numeric literal is an ast.Constant whose value is an int, float, or complex; True and False are not numbers and strings are never reported. A unary minus applied directly to a numeric literal (ast.UnaryOp with USub) is treated as one negative literal: its value is the negated number, its line and col are those of the minus sign, and its text is '-' followed by the literal text, so -5 is reported as '-5' and -1 is allowed by default. Membership in allowed uses numeric equality, so 1.0 is allowed when 1 is. Three places are skipped entirely, including any literal nested inside them: the value of an Assign or AnnAssign statement placed directly in the module body whose targets are all plain names matching [A-Z][A-Z0-9_]* (a tuple target or a lower case name is not skipped, and the same assignment inside a function or class body is not skipped); every default value of a def, async def, or lambda parameter, including keyword-only defaults; and the whole index expression of a subscript, including slice bounds and tuple indexes (the subscripted value itself is still checked). All other code is checked, including function bodies, class bodies, nested functions, and expressions on any line. The result is sorted by (line, col). Invalid source raises SyntaxError (the exception from ast.parse propagates). Example: magic_numbers('LIMIT = 100\ndef f(xs, n=3):\n    y = xs[4] * 7\n    return y * -5\n') -> [(3, 16, '7'), (4, 15, '-5')] because 100 is assigned to an upper case module name, 3 is a default value, 4 is a subscript index, 7 is a plain literal at column 16 of line 3, and -5 is a negative literal starting at the minus sign in column 15 of line 4.

## Reference solution (src/solution.py)

```python
from __future__ import annotations

import ast
import re

_UPPER = re.compile(r"[A-Z][A-Z0-9_]*")


def _is_number(node: ast.AST) -> bool:
    return (
        isinstance(node, ast.Constant)
        and isinstance(node.value, (int, float, complex))
        and not isinstance(node.value, bool)
    )


def _skipped(tree: ast.Module) -> set[int]:
    """Ids of subtrees that are never checked."""
    skip: set[int] = set()
    for stmt in tree.body:
        if isinstance(stmt, ast.Assign):
            targets = stmt.targets
        elif isinstance(stmt, ast.AnnAssign) and stmt.value is not None:
            targets = [stmt.target]
        else:
            continue
        if all(isinstance(t, ast.Name) and _UPPER.fullmatch(t.id) for t in targets):
            skip.add(id(stmt.value))
    for node in ast.walk(tree):
        if isinstance(node, ast.arguments):
            defaults = node.defaults + node.kw_defaults
            skip.update(id(d) for d in defaults if d is not None)
        elif isinstance(node, ast.Subscript):
            skip.add(id(node.slice))
    return skip


def _visit(node, skip, source, allowed, out) -> None:
    if id(node) in skip:
        return
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub) and _is_number(node.operand):
        if -node.operand.value not in allowed:
            text = "-" + ast.get_source_segment(source, node.operand)
            out.append((node.lineno, node.col_offset, text))
        return
    if _is_number(node):
        if node.value not in allowed:
            out.append((node.lineno, node.col_offset, ast.get_source_segment(source, node)))
        return
    for child in ast.iter_child_nodes(node):
        _visit(child, skip, source, allowed, out)


def magic_numbers(
    source: str, allowed: set[int | float] = {0, 1, -1, 2}
) -> list[tuple[int, int, str]]:
    tree = ast.parse(source)
    found: list[tuple[int, int, str]] = []
    _visit(tree, _skipped(tree), source, allowed, found)
    found.sort(key=lambda entry: (entry[0], entry[1]))
    return found
```

## Full test suite (tests/test_solution.py)

```python
from textwrap import dedent

import pytest

from src.solution import magic_numbers


def test_example_from_description():
    src = "LIMIT = 100\ndef f(xs, n=3):\n    y = xs[4] * 7\n    return y * -5\n"
    assert magic_numbers(src) == [(3, 16, "7"), (4, 15, "-5")]


def test_default_allowed_set_skips_zero_one_two_and_minus_one():
    src = "x = 2 + 3\ny = 0 + 1 + -1 + 4\n"
    assert magic_numbers(src) == [(1, 8, "3"), (2, 17, "4")]


def test_empty_module():
    assert magic_numbers("") == []
    assert magic_numbers("x = 1\n") == []


def test_custom_allowed_set_replaces_default():
    src = "x = 1 + 3\n"
    assert magic_numbers(src, {3}) == [(1, 4, "1")]
    assert magic_numbers(src, set()) == [(1, 4, "1"), (1, 8, "3")]


def test_negative_literal_reported_at_minus_sign():
    src = "a = -5\nb = - 6\nc = 7 - 8\n"
    assert magic_numbers(src) == [(1, 4, "-5"), (2, 4, "-6"), (3, 4, "7"), (3, 8, "8")]
    assert magic_numbers("a = -1\nb = -2\n") == [(2, 4, "-2")]
    assert magic_numbers("a = -1\nb = 2\n") == []
    assert magic_numbers("a = -3\n", {-3}) == []


def test_upper_case_module_assignment_skipped():
    src = dedent(
        """
        MAX_SIZE = 10 * 60
        RATE: float = 0.5
        limit = 9
        def f():
            LOCAL = 42
            return LOCAL
        class C:
            SIZE = 33
        """
    )
    assert magic_numbers(src) == [(4, 8, "9"), (6, 12, "42"), (9, 11, "33")]


def test_default_argument_values_skipped():
    src = dedent(
        """
        def f(a=10, *, b=20, c=(30, 40)):
            return a * 50
        g = lambda x=60: x + 70
        async def h(z=80):
            return z
        """
    )
    assert magic_numbers(src) == [(3, 15, "50"), (4, 21, "70")]


def test_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        magic_numbers("x = (3 +\n")


def test_indentation_error_raises_syntax_error():
    with pytest.raises(SyntaxError):
        magic_numbers("def f():\nreturn 3\n")


def test_subscript_index_skipped_but_value_checked():
    src = "a = xs[5]\nb = xs[3:9][7]\nc = (ys * 6)[1, 8]\nd = xs[f(4)]\n"
    assert magic_numbers(src) == [(3, 10, "6")]


def test_booleans_and_strings_are_not_numbers():
    src = "a = True\nb = False\nc = '5'\nd = 5\n"
    assert magic_numbers(src) == [(4, 4, "5")]


def test_sorted_by_line_then_col_not_by_traversal_order():
    src = "g(k=8, *[9])\nh(\n    7,\n    6)\n"
    assert magic_numbers(src) == [(1, 4, "8"), (1, 9, "9"), (3, 4, "7"), (4, 4, "6")]


def test_float_hex_and_underscore_literals_keep_source_text():
    src = "a = 1.0\nb = 2.5\nc = 0x1F\nd = 1_000\ne = 3j\n"
    assert magic_numbers(src) == [(2, 4, "2.5"), (3, 4, "0x1F"), (4, 4, "1_000"), (5, 4, "3j")]


def test_tuple_target_and_nested_bodies_are_checked():
    src = dedent(
        """
        A, B = 3, 4
        def outer():
            def inner():
                return 5
            return inner
        class C:
            def m(self):
                return 6
        """
    )
    assert magic_numbers(src) == [(2, 7, "3"), (2, 10, "4"), (5, 15, "5"), (9, 15, "6")]


def test_constant_after_non_assignment_statement_is_still_exempt():
    src = "import os\nLIMIT = 42\n"
    assert magic_numbers(src) == []


def test_same_line_literals_are_ordered_by_column_not_text():
    found = magic_numbers("f(4, 30)\n", allowed=set())
    assert [entry[2] for entry in found] == ["4", "30"]
```
