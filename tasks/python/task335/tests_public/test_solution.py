import textwrap

import pytest

from src.solution import global_usage


def report(text):
    return global_usage(textwrap.dedent(text).lstrip("\n"))


def test_local_shadow_is_not_a_read():
    src = "x = 1\ndef f():\n    x = 5\n    return x\n"
    assert global_usage(src) == {"declarations": [], "writes": [], "reads": []}


def test_builtins_and_unknown_names_are_not_reads():
    src = "def f():\n    return len(undefined_name)\n"
    assert global_usage(src)["reads"] == []


def test_write_without_global_declaration_is_not_a_write():
    src = "x = 1\ndef f():\n    x = 2\n"
    assert global_usage(src)["writes"] == []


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


def test_global_declared_name_that_is_not_module_level_is_not_a_write():
    src = "def f():\n    global fresh\n    fresh = 1\n"
    result = global_usage(src)
    assert result["declarations"] == [(2, "global", "fresh")]
    assert result["writes"] == []


def test_augmented_and_annotated_module_assignments_count():
    src = "n: int = 0\nm += 1\ndef f():\n    return n + m\n"
    assert global_usage(src)["reads"] == ["m", "n"]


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
