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
