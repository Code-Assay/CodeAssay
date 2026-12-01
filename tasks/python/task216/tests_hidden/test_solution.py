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


def test_indentation_error_raises_syntax_error():
    with pytest.raises(SyntaxError):
        unreachable("def f():\nreturn 1\n")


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
