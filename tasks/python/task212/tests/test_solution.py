from textwrap import dedent

import pytest

from src.solution import long_functions


def _func_with(n_statements: int, name: str = "f") -> str:
    lines = [f"def {name}():"] + [f"    x{i} = {i}" for i in range(n_statements)]
    return "\n".join(lines) + "\n"


def test_example_from_description():
    src = 'def f(x):\n    """doc"""\n    if x:\n        y = 1\n        z = 2\n    return y\n'
    assert long_functions(src, 3) == [("f", 1, 4)]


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


def test_empty_module():
    assert long_functions("", 1) == []


def test_default_threshold_exactly_twenty_not_reported():
    assert long_functions(_func_with(20)) == []


def test_default_threshold_twenty_one_reported():
    assert long_functions(_func_with(21)) == [("f", 1, 21)]


def test_below_threshold_not_reported():
    assert long_functions(_func_with(4), 5) == []
    assert long_functions(_func_with(19)) == []


def test_nested_function_counts_as_one_statement_and_is_reported_separately():
    src = dedent(
        """
        def outer():
            def inner():
                a = 1
                b = 2
                c = 3
            return inner
        """
    )
    # outer: the def statement and the return = 2; inner: 3 statements.
    assert long_functions(src, 2) == [("outer.<locals>.inner", 3, 3)]
    assert long_functions(src, 1) == [("outer", 2, 2), ("outer.<locals>.inner", 3, 3)]


def test_docstring_not_counted_but_later_string_expression_is():
    with_doc = 'def f():\n    "doc"\n    a = 1\n    b = 2\n    c = 3\n'
    assert long_functions(with_doc, 3) == []
    later_string = 'def f():\n    a = 1\n    "note"\n    b = 2\n    c = 3\n'
    assert long_functions(later_string, 3) == [("f", 1, 4)]


def test_nested_statements_counted_recursively():
    src = dedent(
        """
        def f(xs):
            for x in xs:
                if x:
                    try:
                        print(x)
                    except ValueError:
                        pass
                    else:
                        return x
            return None
        """
    )
    # for, if, try, print, pass, return x, return None = 7
    assert long_functions(src, 6) == [("f", 2, 7)]
    assert long_functions(src, 7) == []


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


def test_sorted_by_line_not_by_count():
    src = _func_with(3, "short_first") + _func_with(2, "second")
    assert long_functions(src, 1) == [("short_first", 1, 3), ("second", 5, 2)]


def test_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        long_functions("def f(:\n")


def test_max_statements_zero_raises_value_error():
    with pytest.raises(ValueError):
        long_functions("def f():\n    pass\n", 0)


def test_max_statements_one_is_valid():
    assert long_functions(_func_with(2), 1) == [("f", 1, 2)]
    assert long_functions(_func_with(1), 1) == []
