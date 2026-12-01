import textwrap

import pytest

from src.solution import unused_functions


def check(text):
    return unused_functions(textwrap.dedent(text).lstrip("\n"))


def test_all_used_functions():
    assert check("""
    def a():
        return 1
    def b():
        return a()
    print(b())
    """) == []


def test_recursion_only_counts_as_unused():
    assert check("""
    def fact(n):
        return 1 if n < 2 else n * fact(n - 1)
    """) == [(1, "fact")]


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


def test_async_functions_and_store_context_does_not_count():
    assert check("""
    async def fetch():
        pass
    def compute():
        pass
    compute = 5
    """) == [(1, "fetch"), (3, "compute")]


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
