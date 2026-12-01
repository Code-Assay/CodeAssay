from textwrap import dedent

import pytest

from src.solution import long_functions


def _func_with(n_statements: int, name: str = "f") -> str:
    lines = [f"def {name}():"] + [f"    x{i} = {i}" for i in range(n_statements)]
    return "\n".join(lines) + "\n"


def test_method_uses_class_dot_name():
    src = dedent(
        """
        class C:
            def m(self):
                a = 1
                b = 2
                c = 3
                return a + b + c
        """
    )
    assert long_functions(src, 3) == [("C.m", 3, 4)]


def test_default_threshold_exactly_twenty_not_reported():
    assert long_functions(_func_with(20)) == []


def test_below_threshold_not_reported():
    assert long_functions(_func_with(4), 5) == []
    assert long_functions(_func_with(19)) == []


def test_docstring_not_counted_but_later_string_expression_is():
    with_doc = 'def f():\n    "doc"\n    a = 1\n    b = 2\n    c = 3\n'
    assert long_functions(with_doc, 3) == []
    later_string = 'def f():\n    a = 1\n    "note"\n    b = 2\n    c = 3\n'
    assert long_functions(later_string, 3) == [("f", 1, 4)]


def test_nested_class_qualified_name():
    src = dedent(
        """
        class Outer:
            class Inner:
                def m(self):
                    a = 1
                    return a
        """
    )
    assert long_functions(src, 1) == [("Outer.Inner.m", 4, 2)]


def test_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        long_functions("def f(:\n")


def test_max_statements_one_is_valid():
    assert long_functions(_func_with(2), 1) == [("f", 1, 2)]
    assert long_functions(_func_with(1), 1) == []
