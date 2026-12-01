# task332: Docstring Argument Consistency

## Description

Implement docstring_arg_issues(source: str) -> list[str]. Parse source with ast and examine every function and method (at any nesting level, including definitions inside if, for, while, try, and with blocks) whose docstring contains a Google-style arguments section: a line whose stripped text is exactly 'Args:' or 'Arguments:', followed by the documented entries, which are the subsequent lines indented more than the 'Args:' line whose stripped text matches '<name> (<type>): <text>' or '<name>: <text>' where <name> is an identifier optionally prefixed by one or two asterisks; continuation lines that do not match this shape are ignored, and the section ends at the first blank line or at a line indented no more than the 'Args:' line. The signature parameters are the positional, keyword-only, *args, and **kwargs names, excluding self and cls (as first parameter of a method) and names that start with an underscore. For each function report, in this order, 'line N: <func> documents unknown argument <name>' for every documented name (asterisks removed) not in the signature, then 'line N: <func> is missing documentation for <name>' for every signature parameter not documented, each group in source order of the names; N is the line of the def, and <func> is the qualified name (Class.method, outer.inner). Functions without such a section produce nothing. Invalid source raises SyntaxError; non-str source raises TypeError. Example: def f(a, b) whose docstring Args section lists a and c gives ['line 1: f documents unknown argument c', 'line 1: f is missing documentation for b'].

## Reference solution (src/solution.py)

```python
import ast
import re

_ENTRY = re.compile(r"^\*{0,2}([A-Za-z_][A-Za-z0-9_]*)(?:\s*\([^)]*\))?:")


def _documented(docstring: str) -> list:
    lines = docstring.splitlines()
    names: list = []
    for index, line in enumerate(lines):
        if line.strip() in ("Args:", "Arguments:"):
            base = len(line) - len(line.lstrip())
            for entry in lines[index + 1:]:
                if not entry.strip() or len(entry) - len(entry.lstrip()) <= base:
                    break
                m = _ENTRY.match(entry.strip())
                if m:
                    names.append(m.group(1))
            return names
    return names


def _signature(func, is_method: bool) -> list:
    a = func.args
    names = [p.arg for p in a.posonlyargs + a.args]
    if is_method and names and names[0] in ("self", "cls"):
        names = names[1:]
    if a.vararg:
        names.append(a.vararg.arg)
    names += [p.arg for p in a.kwonlyargs]
    if a.kwarg:
        names.append(a.kwarg.arg)
    return [n for n in names if not n.startswith("_")]


def docstring_arg_issues(source: str) -> list:
    if not isinstance(source, str):
        raise TypeError("source must be a str")
    tree = ast.parse(source)
    issues: list = []

    def visit(body, prefix: str, in_class: bool) -> None:
        for node in body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                name = prefix + node.name
                doc = ast.get_docstring(node, clean=False)
                if doc is not None and any(l.strip() in ("Args:", "Arguments:") for l in doc.splitlines()):
                    documented = _documented(doc)
                    params = _signature(node, in_class)
                    for d in documented:
                        if d not in params:
                            issues.append(f"line {node.lineno}: {name} documents unknown argument {d}")
                    for p in params:
                        if p not in documented:
                            issues.append(f"line {node.lineno}: {name} is missing documentation for {p}")
                visit(node.body, name + ".", False)
            elif isinstance(node, ast.ClassDef):
                visit(node.body, prefix + node.name + ".", True)
            else:
                for child in ast.iter_child_nodes(node):
                    if isinstance(child, ast.stmt):
                        visit([child], prefix, in_class)
                    elif isinstance(getattr(child, "body", None), list):
                        visit(child.body, prefix, in_class)

    visit(tree.body, "", False)
    return issues
```

## Full test suite (tests/test_solution.py)

```python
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
```
