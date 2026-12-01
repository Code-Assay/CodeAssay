import textwrap

import pytest

from src.solution import global_usage


def report(text):
    return global_usage(textwrap.dedent(text).lstrip("\n"))


def test_worked_example():
    src = "x = 1\ndef f():\n    global x\n    x = 2\ndef g():\n    return x\n"
    assert global_usage(src) == {"declarations": [(3, "global", "x")], "writes": ["x"], "reads": ["x"]}


def test_local_shadow_is_not_a_read():
    src = "x = 1\ndef f():\n    x = 5\n    return x\n"
    assert global_usage(src) == {"declarations": [], "writes": [], "reads": []}


def test_invalid_source_and_non_str():
    with pytest.raises(SyntaxError):
        global_usage("def f(:")
    with pytest.raises(TypeError):
        global_usage(None)


def test_builtins_and_unknown_names_are_not_reads():
    src = "def f():\n    return len(undefined_name)\n"
    assert global_usage(src)["reads"] == []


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


def test_write_without_global_declaration_is_not_a_write():
    src = "x = 1\ndef f():\n    x = 2\n"
    assert global_usage(src)["writes"] == []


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


def test_parameters_loop_targets_and_with_as_bind_locally():
    src = """
    x = y = z = w = 1
    def f(x):
        for y in []:
            pass
        with open('f') as z:
            pass
        try:
            pass
        except Exception as w:
            pass
        return x + y + z + w
    """
    assert report(src)["reads"] == []


def test_declarations_sorted_by_line_then_name():
    src = "a = b = 0\ndef f():\n    global b, a\n    a = b = 1\n"
    assert global_usage(src) == {"declarations": [(3, "global", "a"), (3, "global", "b")], "writes": ["a", "b"], "reads": []}


def test_global_declared_name_that_is_not_module_level_is_not_a_write():
    src = "def f():\n    global fresh\n    fresh = 1\n"
    result = global_usage(src)
    assert result["declarations"] == [(2, "global", "fresh")]
    assert result["writes"] == []


def test_empty_module():
    assert global_usage("") == {"declarations": [], "writes": [], "reads": []}


def test_augmented_and_annotated_module_assignments_count():
    src = "n: int = 0\nm += 1\ndef f():\n    return n + m\n"
    assert global_usage(src)["reads"] == ["m", "n"]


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


def test_bare_annotations_and_nested_definitions_do_not_stop_the_scan():
    source = (
        "x: int\n"
        "y = 1\n"
        "z = 2\n"
        "def f():\n"
        "    y = 5\n"
        "    def inner():\n"
        "        pass\n"
        "    return y\n"
        "def g():\n"
        "    print(z)\n"
        "    class Inner:\n"
        "        pass\n"
    )
    result = global_usage(source)
    assert result["reads"] == ["z"]
    assert result["writes"] == []


def test_global_in_one_nested_function_does_not_apply_to_another():
    src = "x = 1\ndef outer():\n    def a():\n        global x\n    def b():\n        x = 2\n"
    assert global_usage(src)["writes"] == []
    assert global_usage(src + "    def c():\n        global x\n        x = 3\n")["writes"] == ["x"]


def test_comprehension_targets_and_lambda_parameters_bind_only_locally():
    src = (
        "x = 1\n"
        "y = 2\n"
        "def f():\n"
        "    a = [x for x in range(3)]\n"
        "    g = lambda y: y + 1\n"
        "    return x\n"
        "def h():\n"
        "    return [y for _ in range(2)]\n"
    )
    assert global_usage(src)["reads"] == ["x", "y"]
    assert global_usage("x = 1\ndef f():\n    return [x for x in range(3)]\n")["reads"] == []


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


def test_lambdas_and_comprehensions_do_not_stop_the_scan_or_leak_their_parameters():
    source = (
        "y = 1\n"
        "z = 2\n"
        "w = 0\n"
        "q = 0\n"
        "def f():\n"
        "    global y\n"
        "    y = 5\n"
        "    g = lambda a: a\n"
        "    return g\n"
        "def h():\n"
        "    w = 3\n"
        "    k = [i for i in range(2)]\n"
        "    return w + z\n"
        "def m():\n"
        "    return (lambda q: q)(2)\n"
    )
    result = global_usage(source)
    assert result["reads"] == ["z"]
    assert result["writes"] == ["y"]
