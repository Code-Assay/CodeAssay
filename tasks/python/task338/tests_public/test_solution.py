import textwrap

import pytest

from src.solution import parametrize_arity_issues, parametrize_duplicates


def src(text):
    return textwrap.dedent(text).lstrip("\n")


def test_no_duplicates_and_matching_arity():
    code = src("""
    @pytest.mark.parametrize("a, b", [(1, 2), (2, 1)])
    def test_ok(a, b):
        pass
    """)
    assert parametrize_duplicates(code) == []
    assert parametrize_arity_issues(code) == []


def test_bare_and_one_tuple_cases_are_equal():
    code = src("""
    @parametrize('x', [1, (1,), [1], 2])
    def test_b(x):
        pass
    """)
    assert parametrize_duplicates(code) == [("test_b", "x", [1, 2])]


def test_non_literal_decorators_are_skipped():
    code = src("""
    CASES = [1, 1]
    @pytest.mark.parametrize('x', CASES)
    def test_v(x):
        pass
    @pytest.mark.parametrize(NAMES, [1, 1])
    def test_w(x):
        pass
    """)
    assert parametrize_duplicates(code) == []
    assert parametrize_arity_issues(code) == []


def test_other_decorators_and_marks_are_ignored():
    code = src("""
    @pytest.mark.skip
    @functools.lru_cache
    @pytest.mark.parametrize('x', [1])
    def test_s(x):
        pass
    """)
    assert parametrize_duplicates(code) == []
    assert parametrize_arity_issues(code) == []


def test_multiple_functions_in_source_order():
    code = src("""
    @pytest.mark.parametrize('x', [1, 1])
    def test_first(x):
        pass
    @pytest.mark.parametrize('y', [2, 3])
    def test_second(y):
        pass
    @pytest.mark.parametrize('z', ['a', 'a', 'a'])
    def test_third(z):
        pass
    """)
    assert parametrize_duplicates(code) == [("test_first", "x", [1]), ("test_third", "z", [1, 2])]


def test_empty_module_and_decorator_with_one_argument():
    assert parametrize_duplicates("") == []
    assert parametrize_duplicates("@pytest.mark.parametrize('x')\ndef test_o(x):\n    pass\n") == []


def test_other_decorators_before_parametrize_are_skipped():
    source = (
        "import pytest\n"
        "@pytest.mark.slow\n"
        "@pytest.mark.parametrize(names, [1])\n"
        "@pytest.mark.parametrize('a,b', [(1,)])\n"
        "def test_a(a, b):\n"
        "    pass\n"
    )
    assert parametrize_arity_issues(source) == [("test_a", 0)]
