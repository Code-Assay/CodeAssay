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


def test_fully_documented_function_has_no_issues():
    src = '''
    def g(x, y=1, *args, z, **kwargs):
        """Summary.

        Args:
            x: one
            y (int, optional): two
            *args: rest
            z: kw
            **kwargs: extra
        """
    '''
    assert check(src) == []


def test_invalid_source_and_non_str():
    with pytest.raises(SyntaxError):
        docstring_arg_issues("def f(:")
    with pytest.raises(TypeError):
        docstring_arg_issues(None)


def test_methods_skip_self_and_are_qualified():
    src = '''
    class C:
        def m(self, a):
            """M.

            Args:
                a: ok
            """
        @classmethod
        def k(cls, b):
            """K.

            Arguments:
                b: fine
                d: wrong
            """
    '''
    assert check(src) == ["line 9: C.k documents unknown argument d"]


def test_functions_without_args_section_are_ignored():
    src = '''
    def h(a):
        """No section here. Args are not listed."""
    def i(a):
        pass
    '''
    assert check(src) == []


def test_underscore_parameters_are_ignored():
    src = '''
    def f(a, _cache):
        """F.

        Args:
            a: doc
        """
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


def test_nested_function_qualified_name():
    src = '''
    def outer(x):
        """O.

        Args:
            x: ok
        """
        def inner(y):
            """I.

            Args:
                q: nope
            """
    '''
    assert check(src) == ["line 7: outer.inner documents unknown argument q", "line 7: outer.inner is missing documentation for y"]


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


def test_order_unknown_then_missing_in_source_order():
    src = '''
    def f(a, b, c):
        """F.

        Args:
            z: no
            y: no
            b: yes
        """
    '''
    assert check(src) == [
        "line 1: f documents unknown argument z",
        "line 1: f documents unknown argument y",
        "line 1: f is missing documentation for a",
        "line 1: f is missing documentation for c",
    ]


def test_async_function_and_empty_module():
    assert check('async def f(a):\n    """F.\n\n    Args:\n        a: ok\n    """\n') == []
    assert docstring_arg_issues("") == []


def test_args_block_ends_at_the_next_section_without_a_blank_line():
    source = (
        "def f(a, result):\n"
        '    """Do it.\n'
        "\n"
        "    Args:\n"
        "        a: first\n"
        "    Returns:\n"
        "        result: the value\n"
        '    """\n'
    )
    assert docstring_arg_issues(source) == ["line 1: f is missing documentation for result"]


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


def test_definitions_inside_control_flow_blocks_are_examined():
    source = (
        "if True:\n"
        "    def f(a, b):\n"
        '        """F.\n'
        "\n"
        "        Args:\n"
        "            a: ok\n"
        '        """\n'
        "class C:\n"
        "    try:\n"
        "        def m(self, q):\n"
        '            """M.\n'
        "\n"
        "            Args:\n"
        "                z: no\n"
        '            """\n'
        "    except Exception:\n"
        "        pass\n"
    )
    assert docstring_arg_issues(source) == [
        "line 2: f is missing documentation for b",
        "line 10: C.m documents unknown argument z",
        "line 10: C.m is missing documentation for q",
    ]
