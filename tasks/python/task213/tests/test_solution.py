from textwrap import dedent

import pytest

from src.solution import functions_over, max_nesting


def test_example_from_description():
    src = (
        "def f(x):\n    if x:\n        for i in x:\n            pass\n"
        "    elif x is None:\n        return 1\n    return 0\n\n"
        "def g():\n    return 1\n"
    )
    assert max_nesting(src) == {"f": 2, "g": 0}
    assert functions_over(src, 1) == ["f"]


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


def test_empty_module():
    assert max_nesting("") == {}
    assert functions_over("", 0) == []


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


def test_try_parts_each_add_one_level():
    src = dedent(
        """
        def f():
            try:
                pass
            except ValueError:
                if True:
                    pass
            else:
                pass
            finally:
                pass
        """
    )
    assert max_nesting(src) == {"f": 2}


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


def test_methods_not_reported_but_nested_class_counts_for_parent():
    src = dedent(
        """
        class C:
            def m(self):
                if self:
                    pass

        def f():
            class Local:
                def m(self):
                    while True:
                        pass
            return Local
        """
    )
    assert max_nesting(src) == {"f": 1}


def test_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        max_nesting("def f(:\n")


def test_functions_over_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        functions_over("def f():\nreturn 1\n", 0)


def test_functions_over_limit_boundaries():
    src = "def f(x):\n    if x:\n        if x:\n            pass\n"
    assert max_nesting(src) == {"f": 2}
    assert functions_over(src, 1) == ["f"]
    assert functions_over(src, 2) == []
    assert functions_over(src, 3) == []


def test_match_case_bodies_add_one_level():
    src = dedent(
        """
        def f(x):
            match x:
                case 1:
                    pass
                case _:
                    for i in x:
                        pass
        """
    )
    assert max_nesting(src) == {"f": 2}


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


def test_loop_else_and_async_blocks_add_levels():
    src = dedent(
        """
        async def f(xs):
            for x in xs:
                pass
            else:
                async with xs:
                    async for y in xs:
                        pass
        """
    )
    assert max_nesting(src) == {"f": 3}


def test_function_without_blocks_has_depth_zero():
    src = "def f(x):\n    y = x + 1\n    z = [i for i in y if i]\n    return z\n"
    assert max_nesting(src) == {"f": 0}
    assert functions_over(src, 0) == []
