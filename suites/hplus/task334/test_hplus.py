import pytest

from src.solution import raise_without_from, swallowed_exceptions


def test_rule04_raise_inside_function_nested_in_handler_is_not_reported():
    """Rule 4: but not inside a function [...] nested in it"""
    only_in_function = (
        "try:\n"
        "    load()\n"
        "except OSError:\n"
        "    def fallback():\n"
        '        raise LookupError("missing")\n'
        "    fallback()\n"
    )
    assert raise_without_from(only_in_function) == []
    function_in_if = (
        "try:\n"
        "    load()\n"
        "except OSError:\n"
        "    if retry:\n"
        "        def again():\n"
        '            raise TimeoutError("late")\n'
        '    raise RuntimeError("failed")\n'
    )
    assert raise_without_from(function_in_if) == [7]


def test_rule05_raise_inside_class_nested_in_handler_is_not_reported():
    """Rule 5: or class definition nested in it"""
    only_in_class = (
        "try:\n"
        "    load()\n"
        "except OSError:\n"
        "    class Fallback:\n"
        '        raise NotImplementedError("no fallback")\n'
    )
    assert raise_without_from(only_in_class) == []
    class_and_handler = (
        "try:\n"
        "    load()\n"
        "except OSError:\n"
        "    class Fallback:\n"
        "        if STRICT:\n"
        '            raise NotImplementedError("strict")\n'
        '    raise RuntimeError("failed")\n'
    )
    assert raise_without_from(class_and_handler) == [7]


def test_rule06_bare_raise_is_not_reported():
    """Rule 6: a bare raise (no expression) is fine"""
    source = (
        "try:\n"
        "    step()\n"
        "except OSError as err:\n"
        "    if err.errno:\n"
        "        raise\n"
        '    raise RuntimeError("step failed")\n'
    )
    assert raise_without_from(source) == [6]


def test_rule07_raise_from_a_name_is_not_reported():
    """Rule 7: and raise X from e [...] is fine"""
    source = (
        "try:\n"
        "    step()\n"
        "except KeyError as exc:\n"
        "    if strict:\n"
        '        raise LookupError("no key") from exc\n'
        '    raise ValueError("bad key")\n'
    )
    assert raise_without_from(source) == [6]


def test_rule08_raise_from_none_is_not_reported():
    """Rule 8: or raise X from None is fine"""
    source = (
        "try:\n"
        "    step()\n"
        "except KeyError:\n"
        "    with cleanup():\n"
        '        raise LookupError("no key") from None\n'
        "except OSError:\n"
        '    raise RuntimeError("io")\n'
    )
    assert raise_without_from(source) == [7]


def test_rule10_handler_with_other_statements_is_not_swallowed():
    """Rule 10: whose body consists only of"""
    source = (
        "for item in items:\n"
        "    try:\n"
        "        work(item)\n"
        "    except ValueError:\n"
        "        count += 1\n"
        "        continue\n"
        "    except KeyError:\n"
        "        pass\n"
        "        report(item)\n"
    )
    assert swallowed_exceptions(source) == []


def test_rule14_handler_with_a_mix_of_the_named_statements_is_swallowed():
    """Rule 14: or any combination of those"""
    source = (
        "for item in items:\n"
        "    try:\n"
        "        work(item)\n"
        "    except ValueError:\n"
        "        pass\n"
        "        continue\n"
        "    except KeyError:\n"
        '        """nothing to do"""\n'
        "        pass\n"
        "    except OSError:\n"
        '        """skip this item"""\n'
        "        pass\n"
        "        continue\n"
    )
    assert swallowed_exceptions(source) == [4, 7, 10]


def test_rule18_bytes_source_raises_type_error():
    """Rule 18: non-str source raises TypeError"""
    with pytest.raises(TypeError):
        raise_without_from(b"x = 1")
    with pytest.raises(TypeError):
        swallowed_exceptions(b"x = 1")
