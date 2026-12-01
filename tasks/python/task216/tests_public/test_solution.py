from textwrap import dedent

import pytest

from src.solution import unreachable


def test_statement_after_return_in_function():
    assert unreachable("def f():\n    return 1\n    x = 2\n") == [3]
    assert unreachable("def f():\n    x = 2\n    return x\n") == []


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


def test_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        unreachable("def f(:\n    return 1\n")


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


def test_only_first_unreachable_statement_per_block_is_reported():
    src = "def f():\n    return 1\n    x = 1\n    return 2\n    y = 2\n"
    assert unreachable(src) == [3]
