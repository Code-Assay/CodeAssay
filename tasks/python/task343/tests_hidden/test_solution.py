import textwrap

import pytest

from src.solution import unused_functions


def check(text):
    return unused_functions(textwrap.dedent(text).lstrip("\n"))


def test_worked_examples():
    assert unused_functions("def a(): pass\ndef b(): return a()\n") == [(2, "b")]
    assert unused_functions("def a(): pass\ndef b(): return a()\n__all__ = ['b']\n") == []


def test_invalid_source_and_non_str():
    with pytest.raises(SyntaxError):
        unused_functions("def (")
    with pytest.raises(TypeError):
        unused_functions(None)


def test_dunder_and_decorated_functions_are_excluded():
    assert check("""
    def __getattr__(name):
        pass
    @app.route("/")
    def view():
        pass
    def helper():
        pass
    """) == [(6, "helper")]


def test_reference_in_default_value_and_comprehension():
    assert check("""
    def make():
        return 1
    def f(x=make()):
        return x
    def g():
        return 0
    values = [g() for _ in range(2)]
    """) == [(3, "f")]


def test_nested_functions_are_not_candidates():
    assert check("""
    def outer():
        def inner():
            pass
        return 1
    """) == [(1, "outer")]


def test_empty_module_and_sorted_output():
    assert unused_functions("") == []
    assert check("""
    def z():
        pass
    def a():
        pass
    """) == [(1, "z"), (3, "a")]
