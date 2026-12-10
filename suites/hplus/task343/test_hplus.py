import pytest

from src.solution import unused_functions


def _module(*lines):
    return "\n".join(lines) + "\n"


def test_rule01_async_function_is_a_candidate():
    """Rule 1: or async def"""
    source = _module(
        "async def poll():",
        "    return 1",
        "async def drain():",
        "    return await poll()",
    )
    assert unused_functions(source) == [(3, "drain")]
    assert unused_functions(_module("async def lonely():", "    pass")) == [(1, "lonely")]


def test_rule04_name_in_store_or_del_context_is_not_a_use():
    """Rule 4: with Load context"""
    source = _module(
        "def helper():",
        "    pass",
        "def spare():",
        "    pass",
        "def tick():",
        "    pass",
        "helper = None",
        "del spare",
        "for tick in ():",
        "    pass",
    )
    assert unused_functions(source) == [(1, "helper"), (3, "spare"), (5, "tick")]


def test_rule05_attribute_name_counts_as_a_use():
    """Rule 5: or as the attribute name in an Attribute node (to catch self.name style references)"""
    source = _module(
        "def render():",
        "    pass",
        "def cleanup():",
        "    pass",
        "def idle():",
        "    pass",
        "class View:",
        "    def show(self):",
        "        return self.render()",
        "hook = registry.cleanup",
    )
    assert unused_functions(source) == [(5, "idle")]


def test_rule07_reference_inside_a_class_counts():
    """Rule 7: classes"""
    source = _module(
        "def default_size():",
        "    return 3",
        "def build():",
        "    return []",
        "def unused():",
        "    pass",
        "class Box:",
        "    size = default_size()",
        "    def fill(self):",
        "        return build()",
    )
    assert unused_functions(source) == [(5, "unused")]


def test_rule08_reference_in_a_decorator_of_another_definition_counts():
    """Rule 8: decorators of other definitions"""
    source = _module(
        "def trace(fn):",
        "    return fn",
        "def register(cls):",
        "    return cls",
        "def retry(times):",
        "    return lambda fn: fn",
        "def unused():",
        "    pass",
        "@trace",
        "def job():",
        "    pass",
        "@register",
        "class Plugin:",
        "    @retry(3)",
        "    def run(self):",
        "        pass",
    )
    assert unused_functions(source) == [(7, "unused")]


def test_rule11_reference_inside_own_body_does_not_count():
    """Rule 11: references inside the function's own body, including recursive calls, do not count"""
    source = _module(
        "def countdown(n):",
        "    return n if n == 0 else countdown(n - 1)",
        "def memo(n):",
        "    memo.calls = getattr(memo, 'calls', 0) + 1",
        "    return n",
        "def walk(tree):",
        "    return [walk(child) for child in tree]",
    )
    assert unused_functions(source) == [(1, "countdown"), (3, "memo"), (6, "walk")]


def test_rule13_double_underscores_at_one_end_only_are_reported():
    """Rule 13: start and end"""
    source = _module(
        "def __setup():",
        "    pass",
        "def teardown__():",
        "    pass",
        "def __call__():",
        "    pass",
    )
    assert unused_functions(source) == [(1, "__setup"), (3, "teardown__")]


def test_rule15_all_assigned_inside_a_function_or_class_does_not_export():
    """Rule 15: module-level assignment to __all__"""
    source = _module(
        "def alpha():",
        "    pass",
        "def configure():",
        "    __all__ = ['alpha', 'configure']",
        "class Namespace:",
        "    __all__ = ['beta']",
        "def beta():",
        "    pass",
    )
    assert unused_functions(source) == [(1, "alpha"), (3, "configure"), (7, "beta")]


def test_rule16_all_that_is_not_a_list_or_tuple_literal_does_not_export():
    """Rule 16: whose value is a list or tuple literal"""
    assert unused_functions(_module("__all__ = {'gamma'}", "def gamma():", "    pass")) == [(2, "gamma")]
    assert unused_functions(_module("__all__ = 'delta'", "def delta():", "    pass")) == [(2, "delta")]
    assert unused_functions(_module("__all__ = sorted(['omega'])", "def omega():", "    pass")) == [(2, "omega")]


def test_rule17_all_given_as_a_tuple_literal_exports():
    """Rule 17: or tuple"""
    source = _module(
        "def main():",
        "    pass",
        "def extra():",
        "    pass",
        "def spare():",
        "    pass",
        "__all__ = ('main', 'extra')",
    )
    assert unused_functions(source) == [(5, "spare")]


def test_rule22_source_that_is_not_a_str_raises_type_error():
    """Rule 22: non-str source raises TypeError"""
    for bad in (b"def a(): pass\n", bytearray(b"x = 1\n"), ["def a(): pass"], 7):
        with pytest.raises(TypeError):
            unused_functions(bad)
