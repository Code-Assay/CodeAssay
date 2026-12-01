# task216: Unreachable Code Detector

## Description

unreachable(source: str) -> list[int] parses a string of Python source with the ast module and returns the 1-based line numbers of statements that can never run because an earlier statement in the same block always leaves that block. A block is any list of statements: the module body, a def or async def body, a class body, the body and else part of if, for, async for, and while, a with or async with body, the body, each except handler, the else part, and the finally part of try, and each case body of match. A statement terminates its block when it is return, raise, break, or continue, or when it is an if statement with an else part in which both the if body and the else part contain a terminating statement (an elif chain is nested if statements, so every branch must terminate, including a final else). Loops, try, with, and match statements never terminate a block by this rule. For each block, scan the statements in order; when a statement terminates the block and another statement follows it, report the line of that next statement and report nothing else for this block. Every block is scanned, including blocks nested inside unreachable statements. The result is sorted ascending and contains no duplicates. Invalid source raises SyntaxError (the exception from ast.parse propagates). Example: unreachable('def f(x):\n    if x:\n        return 1\n    else:\n        return 2\n    print(1)\n\ndef g(xs):\n    for x in xs:\n        continue\n        print(x)\n        print(x)\n    return xs\n    return None\n') -> [6, 11, 14] because both branches of the if return so line 6 is unreachable, only the first statement after continue (line 11) is reported for the loop body, and line 14 follows the return on line 13.

## Reference solution (src/solution.py)

```python
from __future__ import annotations

import ast

_TERMINAL = (ast.Return, ast.Raise, ast.Break, ast.Continue)
_TRIES = (ast.Try,) + ((ast.TryStar,) if hasattr(ast, "TryStar") else ())


def _block_terminates(stmts: list[ast.stmt]) -> bool:
    return any(_terminates(stmt) for stmt in stmts)


def _terminates(stmt: ast.stmt) -> bool:
    if isinstance(stmt, _TERMINAL):
        return True
    if isinstance(stmt, ast.If) and stmt.orelse:
        return _block_terminates(stmt.body) and _block_terminates(stmt.orelse)
    return False


def _child_blocks(stmt: ast.stmt) -> list[list[ast.stmt]]:
    if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return [stmt.body]
    if isinstance(stmt, (ast.If, ast.For, ast.AsyncFor, ast.While)):
        return [stmt.body, stmt.orelse]
    if isinstance(stmt, (ast.With, ast.AsyncWith)):
        return [stmt.body]
    if isinstance(stmt, _TRIES):
        blocks = [stmt.body, stmt.orelse, stmt.finalbody]
        blocks.extend(handler.body for handler in stmt.handlers)
        return blocks
    if isinstance(stmt, ast.Match):
        return [case.body for case in stmt.cases]
    return []


def _scan(stmts: list[ast.stmt], found: set[int]) -> None:
    for index, stmt in enumerate(stmts):
        if _terminates(stmt) and index + 1 < len(stmts):
            found.add(stmts[index + 1].lineno)
            break
    for stmt in stmts:
        for block in _child_blocks(stmt):
            _scan(block, found)


def unreachable(source: str) -> list[int]:
    tree = ast.parse(source)
    found: set[int] = set()
    _scan(tree.body, found)
    return sorted(found)
```

## Full test suite (tests/test_solution.py)

```python
from textwrap import dedent

import pytest

from src.solution import unreachable


def test_example_from_description():
    src = (
        "def f(x):\n    if x:\n        return 1\n    else:\n        return 2\n"
        "    print(1)\n\ndef g(xs):\n    for x in xs:\n        continue\n"
        "        print(x)\n        print(x)\n    return xs\n    return None\n"
    )
    assert unreachable(src) == [6, 11, 14]


def test_statement_after_return_in_function():
    assert unreachable("def f():\n    return 1\n    x = 2\n") == [3]
    assert unreachable("def f():\n    x = 2\n    return x\n") == []


def test_empty_module_and_module_without_issues():
    assert unreachable("") == []
    src = dedent(
        """
        import os

        def f(x):
            if x:
                return 1
            return 2
        """
    )
    assert unreachable(src) == []


def test_raise_break_and_continue_each_terminate():
    src = dedent(
        """
        def f(xs):
            for x in xs:
                if x:
                    break
                    a = 1
                else:
                    continue
                    b = 2
            raise ValueError
            c = 3
        """
    )
    assert unreachable(src) == [6, 9, 11]


def test_only_first_per_block_but_nested_blocks_still_scanned():
    src = dedent(
        """
        def f(x):
            return 0
            if x:
                return 1
                y = 2
            z = 3
            w = 4
        """
    )
    assert unreachable(src) == [4, 6]


def test_if_without_else_or_with_one_terminating_branch_does_not_terminate():
    src = dedent(
        """
        def f(x):
            if x:
                return 1
            print(1)

        def g(x):
            if x:
                return 1
            else:
                print(2)
            print(3)

        def h(x):
            if x:
                print(4)
            else:
                return 5
            print(6)
        """
    )
    assert unreachable(src) == []


def test_elif_chain_terminates_only_with_terminating_final_else():
    with_else = dedent(
        """
        def f(x):
            if x == 1:
                return 1
            elif x == 2:
                raise ValueError
            else:
                return 3
            print(1)
        """
    )
    assert unreachable(with_else) == [9]
    without_else = dedent(
        """
        def f(x):
            if x == 1:
                return 1
            elif x == 2:
                return 2
            print(1)
        """
    )
    assert unreachable(without_else) == []


def test_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        unreachable("def f(:\n    return 1\n")


def test_indentation_error_raises_syntax_error():
    with pytest.raises(SyntaxError):
        unreachable("def f():\nreturn 1\n")


def test_try_parts_and_loop_else_are_blocks():
    src = dedent(
        """
        def f(xs):
            try:
                return 1
                a = 1
            except ValueError:
                raise
                b = 2
            else:
                return 2
                c = 3
            finally:
                pass
            while xs:
                pass
            else:
                return 4
                d = 5
            return 6
        """
    )
    assert unreachable(src) == [5, 8, 11, 18]


def test_module_and_class_blocks_and_nested_terminating_if():
    src = dedent(
        """
        class C:
            def m(self, a, b):
                if a:
                    if b:
                        return 1
                    else:
                        raise ValueError
                else:
                    return 2
                return 3

        raise SystemExit
        print(1)
        print(2)
        """
    )
    assert unreachable(src) == [11, 14]


def test_with_and_match_bodies_are_blocks():
    src = dedent(
        """
        def f(x, fh):
            with fh:
                return 1
                a = 1
            match x:
                case 1:
                    return 2
                    b = 2
                case _:
                    pass
            return 3
        """
    )
    assert unreachable(src) == [5, 9]


def test_result_sorted_ascending_without_duplicates():
    src = dedent(
        """
        if cond:
            raise ValueError
            a = 1
        else:
            raise KeyError
            b = 2
        c = 3
        """
    )
    result = unreachable(src)
    assert result == [4, 7, 8]
    assert result == sorted(set(result))


def test_only_first_unreachable_statement_per_block_is_reported():
    src = "def f():\n    return 1\n    x = 1\n    return 2\n    y = 2\n"
    assert unreachable(src) == [3]
```
