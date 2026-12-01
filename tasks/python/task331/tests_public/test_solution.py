import textwrap

import pytest

from src.solution import debug_leftovers, has_debug_leftovers


def test_clean_module_has_nothing():
    src = "def f(x):\n    return x + 1\n"
    assert debug_leftovers(src) == []
    assert has_debug_leftovers(src) is False


def test_nested_scopes_are_scanned():
    src = textwrap.dedent("""
    class A:
        def m(self):
            def inner():
                breakpoint()
            print("debug")
    """)
    assert debug_leftovers(src) == [(5, "breakpoint"), (6, "print")]


def test_import_forms():
    src = "import pdb as debugger\nfrom ipdb import set_trace\nimport pdb.custom\nfrom os import path\n"
    assert debug_leftovers(src) == [(1, "import"), (2, "import"), (3, "import")]


def test_same_line_entries_sorted_by_kind():
    src = "import pdb; print(1); pdb.set_trace(); breakpoint()\n"
    assert debug_leftovers(src) == [(1, "breakpoint"), (1, "import"), (1, "print"), (1, "set_trace")]


def test_method_named_print_on_object_is_not_reported():
    assert debug_leftovers("logger.print('x')\nobj.breakpoint()\n") == []
