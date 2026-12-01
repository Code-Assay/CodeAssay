import textwrap

import pytest

from src.solution import debug_leftovers, has_debug_leftovers


def test_worked_examples():
    assert debug_leftovers("import pdb\nprint(1)\npdb.set_trace()\n") == [(1, "import"), (2, "print"), (3, "set_trace")]
    assert debug_leftovers("import sys\nprint('x', file=sys.stderr)\n") == []


def test_invalid_source_and_non_str():
    with pytest.raises(SyntaxError):
        debug_leftovers("print(")
    with pytest.raises(TypeError):
        debug_leftovers(b"print(1)")


def test_print_to_other_file_targets_is_reported():
    src = "import sys\nprint('a', file=sys.stdout)\nprint('b', file=open('x', 'w'))\n"
    assert debug_leftovers(src) == [(2, "print"), (3, "print")]


def test_set_trace_only_on_debug_modules():
    src = "import pdb\nx.set_trace()\npdb.set_trace()\nipdb.set_trace()\n"
    assert debug_leftovers(src) == [(1, "import"), (3, "set_trace"), (4, "set_trace")]


def test_has_debug_leftovers_true():
    assert has_debug_leftovers("breakpoint()\n") is True


def test_print_inside_expression_and_multiline_call():
    src = "value = (print(1) or 2)\nprint(\n    'a',\n)\n"
    assert debug_leftovers(src) == [(1, "print"), (2, "print")]
