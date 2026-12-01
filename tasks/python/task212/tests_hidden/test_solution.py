from textwrap import dedent

import pytest

from src.solution import long_functions


def _func_with(n_statements: int, name: str = "f") -> str:
    lines = [f"def {name}():"] + [f"    x{i} = {i}" for i in range(n_statements)]
    return "\n".join(lines) + "\n"


def test_example_from_description():
    src = 'def f(x):\n    """doc"""\n    if x:\n        y = 1\n        z = 2\n    return y\n'
    assert long_functions(src, 3) == [("f", 1, 4)]


def test_empty_module():
    assert long_functions("", 1) == []


def test_default_threshold_twenty_one_reported():
    assert long_functions(_func_with(21)) == [("f", 1, 21)]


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


def test_sorted_by_line_not_by_count():
    src = _func_with(3, "short_first") + _func_with(2, "second")
    assert long_functions(src, 1) == [("short_first", 1, 3), ("second", 5, 2)]


def test_max_statements_zero_raises_value_error():
    with pytest.raises(ValueError):
        long_functions("def f():\n    pass\n", 0)
