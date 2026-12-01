import textwrap

import pytest

from src.solution import raise_without_from, swallowed_exceptions


def src(text):
    return textwrap.dedent(text).lstrip("\n")


def test_worked_examples():
    assert raise_without_from("try:\n    f()\nexcept ValueError:\n    raise RuntimeError(1)\n") == [4]
    assert swallowed_exceptions("try:\n    f()\nexcept ValueError:\n    pass\n") == [3]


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


def test_invalid_source_and_non_str():
    with pytest.raises(SyntaxError):
        raise_without_from("try:")
    with pytest.raises(TypeError):
        swallowed_exceptions(None)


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


def test_nested_blocks_inside_handler_are_scanned():
    code = src("""
    try:
        f()
    except Exception:
        if cond:
            for _ in range(2):
                raise RuntimeError()
        with lock:
            raise ValueError()
    """)
    assert raise_without_from(code) == [6, 8]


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


def test_swallowed_variants():
    code = src("""
    try:
        f()
    except A:
        \"\"\"ignored\"\"\"
    except B:
        pass
        pass
    except C:
        log()
    for x in xs:
        try:
            g(x)
        except D:
            continue
    """)
    assert swallowed_exceptions(code) == [3, 5, 13]


def test_handler_with_docstring_then_real_work_is_not_swallowed():
    code = src("""
    try:
        f()
    except A:
        \"\"\"note\"\"\"
        handle()
    """)
    assert swallowed_exceptions(code) == []


def test_empty_module_and_no_duplicates():
    assert raise_without_from("") == []
    assert swallowed_exceptions("") == []
    code = src("""
    try:
        f()
    except A:
        try:
            g()
        except B:
            raise C()
    """)
    assert raise_without_from(code) == [7]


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


def test_raise_in_else_or_finally_is_not_in_handler():
    code = src("""
    try:
        f()
    except A:
        log()
    else:
        raise B()
    finally:
        raise C()
    """)
    assert raise_without_from(code) == []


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
