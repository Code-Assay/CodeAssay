import pytest

from src.solution import find_mutable_defaults


def test_rule04_line_of_the_def_when_the_default_is_on_a_later_line():
    """Rule 4: line of the def/async def statement"""
    src = (
        "x = 1\n"
        "def spread(\n"
        "    first,\n"
        "    second=[],\n"
        "):\n"
        "    return first\n"
    )
    assert find_mutable_defaults(src) == [("spread", 2)]


def test_rule07_set_display_default_counts():
    """Rule 7: or a set display ({1, 2})"""
    assert find_mutable_defaults("def tags(seen={'a', 'b'}):\n    return seen\n") == [("tags", 1)]
    assert find_mutable_defaults("y = 0\ndef one(flags={3}):\n    return flags\n") == [("one", 2)]


def test_rule10_call_defaults_do_not_count():
    """Rule 10: calls like list() or dict() do NOT count"""
    assert find_mutable_defaults("def build(items=dict(), extra=list()):\n    return items\n") == []
    src = "def a(x=list()):\n    pass\ndef b(y=[]):\n    pass\n"
    assert find_mutable_defaults(src) == [("b", 3)]


def test_rule11_async_def_is_inspected():
    """Rule 11: Every def and async def is inspected"""
    assert find_mutable_defaults("async def fetch(cache={}):\n    return cache\n") == [("fetch", 1)]
    src = "import os\n\nasync def load(paths=[]):\n    return paths\n"
    assert find_mutable_defaults(src) == [("load", 3)]


def test_rule16_function_with_several_mutable_defaults_is_reported_once():
    """Rule 16: A function is reported at most once even if it has several mutable defaults"""
    assert find_mutable_defaults("def merge(left=[], right=[]):\n    return left\n") == [("merge", 1)]
    src = "x = 1\ndef pick(a={}, b=[], c={}):\n    return a\n"
    assert find_mutable_defaults(src) == [("pick", 2)]


def test_rule17_def_text_inside_a_string_literal_is_ignored():
    """Rule 17: Occurrences of def(...) inside string literals [...] must be ignored"""
    src = (
        'text = "def fake(a=[]): pass"\n'
        "def real(b={}):\n"
        "    return text\n"
    )
    assert find_mutable_defaults(src) == [("real", 2)]
    doc = (
        "def plain(a=1):\n"
        '    """Usage:\n'
        "    def shown(items=[]):\n"
        "        pass\n"
        '    """\n'
        "    return a\n"
    )
    assert find_mutable_defaults(doc) == []


def test_rule18_def_text_inside_a_comment_is_ignored():
    """Rule 18: Occurrences of def(...) inside [...] or comments must be ignored"""
    src = (
        "# def old(a=[]): pass\n"
        "def new(a=None):\n"
        "    return a  # def later(b={}): pass\n"
    )
    assert find_mutable_defaults(src) == []
    src2 = "def keep(c=[]):  # def ghost(d={}):\n    return c\n"
    assert find_mutable_defaults(src2) == [("keep", 1)]


def test_rule19_result_is_sorted_by_line_across_nesting_levels():
    """Rule 19: The result is sorted ascending by (lineno, function_name)"""
    src = (
        "def outer():\n"
        "    def inner(a=[]):\n"
        "        return a\n"
        "    return inner\n"
        "def later(b={}):\n"
        "    return b\n"
    )
    assert find_mutable_defaults(src) == [("inner", 2), ("later", 5)]
    src2 = (
        "class A:\n"
        "    def m(self, x=[]):\n"
        "        return x\n"
        "def top(y={}):\n"
        "    return y\n"
    )
    assert find_mutable_defaults(src2) == [("m", 2), ("top", 4)]


def test_rule20_invalid_source_raises_value_error():
    """Rule 20: Raise ValueError if source is not valid Python (ast.parse raises SyntaxError)"""
    with pytest.raises(ValueError):
        find_mutable_defaults("def broken(a=[]:\n    pass\n")
    with pytest.raises(ValueError):
        find_mutable_defaults("total = = 1\n")


def test_rule21_worked_example():
    r"""Rule 21: Example: find_mutable_defaults('def f(a, b=[]):\n    pass\ndef g(x={}):\n    pass\ndef h(y=(1, 2)):\n    pass') -> [('f', 1), ('g', 3)]"""
    result = find_mutable_defaults('def f(a, b=[]):\n    pass\ndef g(x={}):\n    pass\ndef h(y=(1, 2)):\n    pass')
    assert result == [('f', 1), ('g', 3)]
