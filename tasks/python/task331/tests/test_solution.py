import textwrap

import pytest

from src.solution import debug_leftovers, has_debug_leftovers


def test_worked_examples():
    assert debug_leftovers("import pdb\nprint(1)\npdb.set_trace()\n") == [(1, "import"), (2, "print"), (3, "set_trace")]
    assert debug_leftovers("import sys\nprint('x', file=sys.stderr)\n") == []


def test_clean_module_has_nothing():
    src = "def f(x):\n    return x + 1\n"
    assert debug_leftovers(src) == []
    assert has_debug_leftovers(src) is False


def test_invalid_source_and_non_str():
    with pytest.raises(SyntaxError):
        debug_leftovers("print(")
    with pytest.raises(TypeError):
        debug_leftovers(b"print(1)")


def test_nested_scopes_are_scanned():
    src = textwrap.dedent("""
    class A:
        def m(self):
            def inner():
                breakpoint()
            print("debug")
    """)
    assert debug_leftovers(src) == [(5, "breakpoint"), (6, "print")]


def test_print_to_other_file_targets_is_reported():
    src = "import sys\nprint('a', file=sys.stdout)\nprint('b', file=open('x', 'w'))\n"
    assert debug_leftovers(src) == [(2, "print"), (3, "print")]


def test_import_forms():
    src = "import pdb as debugger\nfrom ipdb import set_trace\nimport pdb.custom\nfrom os import path\n"
    assert debug_leftovers(src) == [(1, "import"), (2, "import"), (3, "import")]


def test_set_trace_only_on_debug_modules():
    src = "import pdb\nx.set_trace()\npdb.set_trace()\nipdb.set_trace()\n"
    assert debug_leftovers(src) == [(1, "import"), (3, "set_trace"), (4, "set_trace")]


def test_same_line_entries_sorted_by_kind():
    src = "import pdb; print(1); pdb.set_trace(); breakpoint()\n"
    assert debug_leftovers(src) == [(1, "breakpoint"), (1, "import"), (1, "print"), (1, "set_trace")]


def test_has_debug_leftovers_true():
    assert has_debug_leftovers("breakpoint()\n") is True


def test_method_named_print_on_object_is_not_reported():
    assert debug_leftovers("logger.print('x')\nobj.breakpoint()\n") == []


def test_print_inside_expression_and_multiline_call():
    src = "value = (print(1) or 2)\nprint(\n    'a',\n)\n"
    assert debug_leftovers(src) == [(1, "print"), (2, "print")]
