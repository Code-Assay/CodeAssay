import textwrap

import pytest

from src.solution import docstring_arg_issues


def check(src):
    return docstring_arg_issues(textwrap.dedent(src).lstrip("\n"))


def test_worked_example():
    src = '''
    def f(a, b):
        """Do it.

        Args:
            a (int): first
            c: extra
        """
    '''
    assert check(src) == ["line 1: f documents unknown argument c", "line 1: f is missing documentation for b"]


def test_invalid_source_and_non_str():
    with pytest.raises(SyntaxError):
        docstring_arg_issues("def f(:")
    with pytest.raises(TypeError):
        docstring_arg_issues(None)


def test_functions_without_args_section_are_ignored():
    src = '''
    def h(a):
        """No section here. Args are not listed."""
    def i(a):
        pass
    '''
    assert check(src) == []


def test_section_ends_at_blank_line_or_dedent():
    src = '''
    def f(a, b):
        """F.

        Args:
            a: doc

            b: after blank, not counted
        Returns:
            c: not an arg
        """
    '''
    assert check(src) == ["line 1: f is missing documentation for b"]


def test_continuation_lines_do_not_create_entries():
    src = '''
    def f(a):
        """F.

        Args:
            a: a long description that
                continues here with words: and a colon
        """
    '''
    assert check(src) == []


def test_async_function_and_empty_module():
    assert check('async def f(a):\n    """F.\n\n    Args:\n        a: ok\n    """\n') == []
    assert docstring_arg_issues("") == []


def test_self_is_only_skipped_for_methods():
    source = (
        "def f(self, x):\n"
        '    """Args:\n'
        "        x: value\n"
        '    """\n'
        "def outer():\n"
        "    def g(self, y):\n"
        '        """Args:\n'
        "            y: value\n"
        '        """\n'
        "class C:\n"
        "    def m(self, z):\n"
        '        """Args:\n'
        "            z: value\n"
        '        """\n'
    )
    assert docstring_arg_issues(source) == [
        "line 1: f is missing documentation for self",
        "line 6: outer.g is missing documentation for self",
    ]
