from textwrap import dedent

import pytest

from src.solution import functions_over, max_nesting


def test_while_inside_with_is_depth_two():
    src = dedent(
        """
        def f(fh):
            with fh:
                while True:
                    break
            return 1
        """
    )
    assert max_nesting(src) == {"f": 2}
    assert functions_over(src, 1) == ["f"]
    assert functions_over(src, 2) == []


def test_elif_chain_does_not_add_levels():
    src = dedent(
        """
        def f(x):
            if x == 1:
                pass
            elif x == 2:
                pass
            elif x == 3:
                if x:
                    pass
            else:
                pass
        """
    )
    assert max_nesting(src) == {"f": 2}
    plain = "def f(x):\n    if x:\n        pass\n    elif x is None:\n        pass\n"
    assert max_nesting(plain) == {"f": 1}


def test_nested_function_blocks_count_for_parent_without_extra_level():
    src = dedent(
        """
        def outer():
            def inner():
                for i in range(3):
                    if i:
                        pass
            return inner
        """
    )
    assert max_nesting(src) == {"outer": 2}
    assert "inner" not in max_nesting(src)


def test_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        max_nesting("def f(:\n")


def test_functions_over_limit_boundaries():
    src = "def f(x):\n    if x:\n        if x:\n            pass\n"
    assert max_nesting(src) == {"f": 2}
    assert functions_over(src, 1) == ["f"]
    assert functions_over(src, 2) == []
    assert functions_over(src, 3) == []


def test_functions_over_sorted_alphabetically_not_by_line():
    src = dedent(
        """
        def zeta():
            if True:
                pass

        def alpha():
            while True:
                pass

        def mid():
            return 0
        """
    )
    assert functions_over(src, 0) == ["alpha", "zeta"]
    assert list(max_nesting(src)) == ["zeta", "alpha", "mid"]


def test_function_without_blocks_has_depth_zero():
    src = "def f(x):\n    y = x + 1\n    z = [i for i in y if i]\n    return z\n"
    assert max_nesting(src) == {"f": 0}
    assert functions_over(src, 0) == []
