import textwrap

import pytest

from src.solution import global_usage


def report(text):
    return global_usage(textwrap.dedent(text).lstrip("\n"))


def test_worked_example():
    src = "x = 1\ndef f():\n    global x\n    x = 2\ndef g():\n    return x\n"
    assert global_usage(src) == {"declarations": [(3, "global", "x")], "writes": ["x"], "reads": ["x"]}


def test_invalid_source_and_non_str():
    with pytest.raises(SyntaxError):
        global_usage("def f(:")
    with pytest.raises(TypeError):
        global_usage(None)


def test_nonlocal_declarations_and_nested_functions():
    src = """
    counter = 0
    def outer():
        total = 0
        def inner():
            nonlocal total
            total += 1
            return counter
        return inner
    """
    result = report(src)
    assert result["declarations"] == [(5, "nonlocal", "total")]
    assert result["writes"] == []
    assert result["reads"] == ["counter"]


def test_module_names_from_imports_defs_loops_and_tuples():
    src = """
    import os
    from json import dumps as dump_it
    a, b = 1, 2
    for i in range(3):
        pass
    class K:
        pass
    def helper():
        pass
    def f():
        return os, dump_it, a, b, i, K, helper
    """
    assert report(src)["reads"] == ["K", "a", "b", "dump_it", "helper", "i", "os"]


def test_declarations_sorted_by_line_then_name():
    src = "a = b = 0\ndef f():\n    global b, a\n    a = b = 1\n"
    assert global_usage(src) == {"declarations": [(3, "global", "a"), (3, "global", "b")], "writes": ["a", "b"], "reads": []}


def test_empty_module():
    assert global_usage("") == {"declarations": [], "writes": [], "reads": []}


def test_starred_targets_bare_annotations_varargs_and_local_imports():
    src = """
    first, *rest = [1, 2, 3]
    later: int
    def f(*args, **kwargs):
        import os
        return args, kwargs, os, rest, first
    def g():
        return later
    """
    result = report(src)
    assert result["reads"] == ["first", "rest"]
    assert result["writes"] == [] and result["declarations"] == []


def test_global_in_one_nested_function_does_not_apply_to_another():
    src = "x = 1\ndef outer():\n    def a():\n        global x\n    def b():\n        x = 2\n"
    assert global_usage(src)["writes"] == []
    assert global_usage(src + "    def c():\n        global x\n        x = 3\n")["writes"] == ["x"]


def test_names_bound_inside_module_level_blocks_are_not_module_level():
    src = (
        "if True:\n"
        "    z = 1\n"
        "try:\n"
        "    import os\n"
        "except ImportError:\n"
        "    os = None\n"
        "for i in range(2):\n"
        "    w = i\n"
        "def f():\n"
        "    return z, os, w, i\n"
    )
    assert global_usage(src)["reads"] == ["i"]
