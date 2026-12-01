import textwrap

import pytest

from src.solution import raise_without_from, swallowed_exceptions


def src(text):
    return textwrap.dedent(text).lstrip("\n")


def test_chained_and_bare_raises_are_fine():
    code = src("""
    try:
        f()
    except ValueError as e:
        raise RuntimeError(1) from e
    except KeyError:
        raise
    except TypeError:
        raise RuntimeError(2) from None
    """)
    assert raise_without_from(code) == []


def test_raise_outside_handler_is_not_reported():
    code = src("""
    def f(x):
        if x:
            raise ValueError(x)
    try:
        f(1)
    except ValueError:
        log()
    """)
    assert raise_without_from(code) == []


def test_nested_function_inside_handler_is_not_scanned():
    code = src("""
    try:
        f()
    except Exception:
        def helper():
            raise RuntimeError()
        class K:
            def m(self):
                raise ValueError()
        helper()
    """)
    assert raise_without_from(code) == []


def test_handler_with_docstring_then_real_work_is_not_swallowed():
    code = src("""
    try:
        f()
    except A:
        \"\"\"note\"\"\"
        handle()
    """)
    assert swallowed_exceptions(code) == []


def test_try_star_handlers_are_included():
    code = src("""
    try:
        f()
    except* ValueError:
        raise RuntimeError()
    except* KeyError:
        pass
    """)
    assert raise_without_from(code) == [4]
    assert swallowed_exceptions(code) == [5]


def test_nested_definitions_in_a_later_handler_do_not_hide_earlier_raises():
    source = (
        "try:\n"
        "    f()\n"
        "except ValueError:\n"
        "    raise RuntimeError(1)\n"
        "except KeyError:\n"
        "    raise RuntimeError(3)\n"
        "    def helper():\n"
        "        raise RuntimeError(2)\n"
        "    class Inner:\n"
        "        pass\n"
    )
    assert raise_without_from(source) == [4, 6]
