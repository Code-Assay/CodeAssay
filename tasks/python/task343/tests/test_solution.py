import textwrap

import pytest

from src.solution import unused_functions


def check(text):
    return unused_functions(textwrap.dedent(text).lstrip("\n"))


def test_worked_examples():
    assert unused_functions("def a(): pass\ndef b(): return a()\n") == [(2, "b")]
    assert unused_functions("def a(): pass\ndef b(): return a()\n__all__ = ['b']\n") == []


def test_all_used_functions():
    assert check("""
    def a():
        return 1
    def b():
        return a()
    print(b())
    """) == []


def test_invalid_source_and_non_str():
    with pytest.raises(SyntaxError):
        unused_functions("def (")
    with pytest.raises(TypeError):
        unused_functions(None)


def test_recursion_only_counts_as_unused():
    assert check("""
    def fact(n):
        return 1 if n < 2 else n * fact(n - 1)
    """) == [(1, "fact")]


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


def test_attribute_and_decorator_references_count():
    assert check("""
    def handler():
        pass
    def deco(fn):
        return fn
    class K:
        def m(self):
            return self.handler()
    @deco
    def other():
        pass
    """) == []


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


def test_all_tuple_and_non_literal_all():
    assert check("""
    __all__ = ('x',)
    def x():
        pass
    def y():
        pass
    """) == [(4, "y")]
    assert check("""
    names = ['x']
    __all__ = names
    def x():
        pass
    """) == [(3, "x")]


def test_nested_functions_are_not_candidates():
    assert check("""
    def outer():
        def inner():
            pass
        return 1
    """) == [(1, "outer")]


def test_async_functions_and_store_context_does_not_count():
    assert check("""
    async def fetch():
        pass
    def compute():
        pass
    compute = 5
    """) == [(1, "fetch"), (3, "compute")]


def test_empty_module_and_sorted_output():
    assert unused_functions("") == []
    assert check("""
    def z():
        pass
    def a():
        pass
    """) == [(1, "z"), (3, "a")]


def test_dunder_only_at_both_ends_is_skipped_and_all_with_names_is_tolerated():
    source = (
        "__all__ = [exported_name, 'kept']\n"
        "def __helper():\n"
        "    pass\n"
        "def helper__():\n"
        "    pass\n"
        "def __init__():\n"
        "    pass\n"
        "def kept():\n"
        "    pass\n"
    )
    assert unused_functions(source) == [(2, "__helper"), (4, "helper__")]
