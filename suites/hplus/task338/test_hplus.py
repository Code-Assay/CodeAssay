import ast

import pytest

from src.solution import parametrize_arity_issues, parametrize_duplicates


def test_rule05_bare_name_parametrize_is_a_parametrize_decorator():
    """Rule 5: or the bare name parametrize"""
    source = (
        "@parametrize('n', [4, 5, 4])\n"
        "def test_bare(n):\n"
        "    pass\n"
        "@parametrize('p,q', [(1, 2), (3,)])\n"
        "def test_pair(p, q):\n"
        "    pass\n"
    )
    assert parametrize_duplicates(source) == [("test_bare", "n", [2])]
    assert parametrize_arity_issues(source) == [("test_pair", 1)]


def test_rule08_call_with_fewer_than_two_positional_arguments_is_ignored():
    """Rule 8: with two positional arguments"""
    source = (
        "@pytest.mark.parametrize('a,b')\n"
        "def test_one(a, b):\n"
        "    pass\n"
        "@mark.parametrize()\n"
        "def test_none():\n"
        "    pass\n"
        "@pytest.mark.parametrize('v', [3, 3])\n"
        "def test_two(v):\n"
        "    pass\n"
    )
    assert parametrize_duplicates(source) == [("test_two", "v", [1])]
    assert parametrize_arity_issues(source) == []


def test_rule11_names_given_as_a_tuple_literal():
    """Rule 11: or tuple literal of string literals"""
    source = (
        "@pytest.mark.parametrize(('a', 'b'), [(1, 2), (3,), (1, 2)])\n"
        "def test_names(a, b):\n"
        "    pass\n"
    )
    assert parametrize_arity_issues(source) == [("test_names", 1)]
    assert [(name, indices) for name, _, indices in parametrize_duplicates(source)] == [("test_names", [2])]


def test_rule12_cases_given_as_a_tuple_literal():
    """Rule 12: and the cases, given as a list or tuple literal"""
    source = (
        "@pytest.mark.parametrize('k', (9, 8, 9))\n"
        "def test_cases(k):\n"
        "    pass\n"
        "@pytest.mark.parametrize('a,b', ((1, 2), (3,)))\n"
        "def test_pairs(a, b):\n"
        "    pass\n"
    )
    assert parametrize_duplicates(source) == [("test_cases", "k", [2])]
    assert parametrize_arity_issues(source) == [("test_pairs", 1)]


def test_rule14_cases_that_are_not_a_list_or_tuple_literal_are_skipped():
    """Rule 14: or cases are not literals of these shapes are skipped"""
    source = (
        "@pytest.mark.parametrize('a,b', load_cases())\n"
        "def test_call(a, b):\n"
        "    pass\n"
        "@pytest.mark.parametrize('a,b', data.CASES)\n"
        "def test_attr(a, b):\n"
        "    pass\n"
        "@pytest.mark.parametrize('a,b', [(n, n) for n in range(3)])\n"
        "def test_comp(a, b):\n"
        "    pass\n"
        "@pytest.mark.parametrize('a,b', {(1,), (1,)})\n"
        "def test_set(a, b):\n"
        "    pass\n"
    )
    assert parametrize_duplicates(source) == []
    assert parametrize_arity_issues(source) == []


def test_rule16_case_given_as_a_list_literal():
    """Rule 16: or list literal of expressions"""
    source = (
        "@pytest.mark.parametrize('a,b', [[1, 2], [3], [4, 5]])\n"
        "def test_lists(a, b):\n"
        "    pass\n"
    )
    assert parametrize_arity_issues(source) == [("test_lists", 1)]


def test_rule19_cases_with_equal_ast_dump_are_duplicates():
    """Rule 19: Two cases are duplicates when ast.dump of their normalized form is equal"""
    source = (
        "@pytest.mark.parametrize('v', ['a', \"a\", 16, 0x10, f(1, 2), f(1,2)])\n"
        "def test_spelling(v):\n"
        "    pass\n"
        "@pytest.mark.parametrize('w', [1, 1.0, True, '1'])\n"
        "def test_values(w):\n"
        "    pass\n"
    )
    assert parametrize_duplicates(source) == [("test_spelling", "v", [1, 3, 5])]


def test_rule20_bare_expression_and_one_element_tuple_are_the_same_case():
    """Rule 20: where a bare expression and a one-element tuple are normalized to the same form"""
    source = (
        "@pytest.mark.parametrize('x', [5, (5,), 'k', ('k',), (6,), 6])\n"
        "def test_forms(x):\n"
        "    pass\n"
    )
    assert parametrize_duplicates(source) == [("test_forms", "x", [1, 3, 5])]


def test_rule21_functions_are_listed_in_source_order():
    """Rule 21: in source order of the decorated functions"""
    source = (
        "@pytest.mark.parametrize('x', [3, 3])\n"
        "def test_zulu(x):\n"
        "    pass\n"
        "class TestMiddle:\n"
        "    @pytest.mark.parametrize('y', [4, 4])\n"
        "    def test_inner(self, y):\n"
        "        pass\n"
        "@pytest.mark.parametrize('z', [5, 6, 5])\n"
        "def test_alpha(z):\n"
        "    pass\n"
    )
    assert parametrize_duplicates(source) == [
        ("test_zulu", "x", [1]),
        ("TestMiddle.test_inner", "y", [1]),
        ("test_alpha", "z", [2]),
    ]


def test_rule23_indices_are_sorted():
    """Rule 23: sorted"""
    source = (
        "@pytest.mark.parametrize('x', [7, 8, 8, 7, 9, 8])\n"
        "def test_mixed(x):\n"
        "    pass\n"
    )
    assert parametrize_duplicates(source) == [("test_mixed", "x", [2, 3, 5])]


def test_rule25_every_repeat_of_a_case_is_listed():
    """Rule 25: of every case"""
    source = (
        "@pytest.mark.parametrize('q', ['s', 's', 't', 's', 's'])\n"
        "def test_many(q):\n"
        "    pass\n"
    )
    assert parametrize_duplicates(source) == [("test_many", "q", [1, 3, 4])]


def test_rule27_functions_without_a_duplicate_are_left_out():
    """Rule 27: for functions that have at least one duplicate"""
    source = (
        "@pytest.mark.parametrize('x', [1, 2, 3])\n"
        "def test_clean(x):\n"
        "    pass\n"
        "@pytest.mark.parametrize('y', [0, 0])\n"
        "def test_repeat(y):\n"
        "    pass\n"
        "class TestGroup:\n"
        "    @mark.parametrize('a,b', [(1, 2), (2, 1)])\n"
        "    def test_pairs(self, a, b):\n"
        "        pass\n"
    )
    assert parametrize_duplicates(source) == [("test_repeat", "y", [1])]
    only_clean = "@pytest.mark.parametrize('x', [1, 2])\ndef test_only(x):\n    pass\n"
    assert parametrize_duplicates(only_clean) == []


def test_rule31_source_that_is_not_a_str_raises_type_error():
    """Rule 31: non-str source raises TypeError"""
    code = b"@pytest.mark.parametrize('x', [1, 1])\ndef test_b(x):\n    pass\n"
    with pytest.raises(TypeError):
        parametrize_duplicates(code)
    with pytest.raises(TypeError):
        parametrize_arity_issues(code)
    with pytest.raises(TypeError):
        parametrize_duplicates(ast.parse("x = 1"))
