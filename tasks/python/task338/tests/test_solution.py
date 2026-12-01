import textwrap

import pytest

from src.solution import parametrize_arity_issues, parametrize_duplicates


def src(text):
    return textwrap.dedent(text).lstrip("\n")


def test_worked_examples():
    dup = src("""
    import pytest
    @pytest.mark.parametrize('x', [1, 2, 1])
    def test_t(x):
        pass
    """)
    assert parametrize_duplicates(dup) == [("test_t", "x", [2])]
    arity = src("""
    @pytest.mark.parametrize('a,b', [(1, 2), (3,)])
    def test_u(a, b):
        pass
    """)
    assert parametrize_arity_issues(arity) == [("test_u", 1)]


def test_no_duplicates_and_matching_arity():
    code = src("""
    @pytest.mark.parametrize("a, b", [(1, 2), (2, 1)])
    def test_ok(a, b):
        pass
    """)
    assert parametrize_duplicates(code) == []
    assert parametrize_arity_issues(code) == []


def test_invalid_source_and_non_str():
    with pytest.raises(SyntaxError):
        parametrize_duplicates("@x(")
    with pytest.raises(TypeError):
        parametrize_arity_issues(None)


def test_bare_and_one_tuple_cases_are_equal():
    code = src("""
    @parametrize('x', [1, (1,), [1], 2])
    def test_b(x):
        pass
    """)
    assert parametrize_duplicates(code) == [("test_b", "x", [1, 2])]


def test_pytest_param_uses_positional_values_only():
    code = src("""
    @pytest.mark.parametrize('a,b', [pytest.param(1, 2, id='first'), (1, 2), pytest.param(3, 4)])
    def test_p(a, b):
        pass
    """)
    assert parametrize_duplicates(code) == [("test_p", "a, b", [1])]
    assert parametrize_arity_issues(code) == []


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


def test_list_of_names_and_class_methods():
    code = src("""
    class TestK:
        @mark.parametrize(['a', 'b'], [(1, 2), (1, 2), (1,)])
        def test_m(self, a, b):
            pass
    """)
    assert parametrize_duplicates(code) == [("TestK.test_m", "a, b", [1])]
    assert parametrize_arity_issues(code) == [("TestK.test_m", 2)]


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


def test_structural_equality_of_expressions():
    code = src("""
    @pytest.mark.parametrize('x', [[1, 2], [1, 2], {'k': 1}, {'k': 1}, f(1), f(1), f(2)])
    def test_e(x):
        pass
    """)
    assert parametrize_duplicates(code) == [("test_e", "x", [1, 3, 5])]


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


def test_arity_with_bare_values_for_two_names():
    code = src("""
    @pytest.mark.parametrize('a, b', [1, (1, 2), (1, 2, 3)])
    def test_a(a, b):
        pass
    """)
    assert parametrize_arity_issues(code) == [("test_a", 0), ("test_a", 2)]


def test_empty_module_and_decorator_with_one_argument():
    assert parametrize_duplicates("") == []
    assert parametrize_duplicates("@pytest.mark.parametrize('x')\ndef test_o(x):\n    pass\n") == []


def test_lookalike_decorators_are_ignored_without_crashing():
    source = (
        "import pytest\n"
        "from pytest import mark\n"
        "@mark.foo('a,b', [(1,)])\n"
        "def test_a(a, b):\n"
        "    pass\n"
        "@foo.parametrize('a,b', [(1,)])\n"
        "def test_b(a, b):\n"
        "    pass\n"
        "@make()('a,b', [(1,)])\n"
        "def test_c(a, b):\n"
        "    pass\n"
        "@pytest.mark.parametrize([x, 'b'], [(1,)])\n"
        "def test_d(x, b):\n"
        "    pass\n"
    )
    assert parametrize_arity_issues(source) == []
    assert parametrize_duplicates(source) == []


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


def test_lookalike_param_calls_are_bare_expressions():
    code = src("""
    @pytest.mark.parametrize('a,b', [foo.param(1, 2), (1, 2), foo.param(1, 2)])
    def test_l(a, b):
        pass
    """)
    assert parametrize_arity_issues(code) == [("test_l", 0), ("test_l", 2)]
    assert parametrize_duplicates(code) == [("test_l", "a, b", [2])]
