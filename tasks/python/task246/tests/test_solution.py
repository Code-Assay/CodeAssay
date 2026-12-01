import pytest

from src.solution import expand


def test_worked_examples():
    assert expand("/users/{id}{?page,sort}", {"id": "a b", "page": 2}) == "/users/a%20b?page=2"
    assert expand("{+path}/x", {"path": "/a/b"}) == "/a/b/x"


def test_simple_expansion_encodes_reserved_characters():
    assert expand("{v}", {"v": "a/b?c"}) == "a%2Fb%3Fc"


def test_unbalanced_braces_raise_value_error():
    with pytest.raises(ValueError):
        expand("/a/{id", {"id": 1})
    with pytest.raises(ValueError):
        expand("/a/id}", {"id": 1})


def test_multiple_variables_joined_by_commas_skipping_missing():
    assert expand("{a,b,c}", {"a": 1, "c": 3}) == "1,3"
    assert expand("{a,b}", {}) == ""


def test_list_values_join_with_commas():
    assert expand("{list}", {"list": ["red", "green blue"]}) == "red,green%20blue"


def test_empty_expression_and_bad_operator_raise_value_error():
    with pytest.raises(ValueError):
        expand("{}", {})
    with pytest.raises(ValueError):
        expand("{#frag}", {"frag": "x"})


def test_query_expansion_with_none_and_missing():
    assert expand("/p{?a,b,c}", {"a": None, "b": "x y", "c": 0}) == "/p?b=x%20y&c=0"
    assert expand("/p{?a}", {}) == "/p"


def test_invalid_variable_name_raises_value_error():
    with pytest.raises(ValueError):
        expand("{a-b}", {"a-b": 1})
    with pytest.raises(ValueError):
        expand("{a,}", {"a": 1})


def test_reserved_expansion_keeps_percent_triplets_and_encodes_others():
    assert expand("{+v}", {"v": "a%20b c"}) == "a%20b%20c"
    assert expand("{+v}", {"v": "50%"}) == "50%25"


def test_unicode_is_percent_encoded_as_utf8_uppercase():
    assert expand("{v}", {"v": "é"}) == "%C3%A9"
    assert expand("{+v}", {"v": "é/"}) == "%C3%A9/"


def test_literal_text_is_copied_and_unreserved_kept():
    assert expand("/a-b/{v}", {"v": "x.y_z~"}) == "/a-b/x.y_z~"


def test_non_str_template_raises_type_error():
    with pytest.raises(TypeError):
        expand(None, {})


def test_numbers_and_empty_string_values():
    assert expand("{n}", {"n": 3.5}) == "3.5"
    assert expand("{e}", {"e": ""}) == ""
    assert expand("{?e}", {"e": ""}) == "?e="


def test_variable_names_may_start_with_underscore():
    assert expand("{_x}", {"_x": 1}) == "1"
    assert expand("{+_p}", {"_p": "/a"}) == "/a"


def test_tuple_values_expand_like_lists():
    assert expand("{v}", {"v": ("a", "b c")}) == "a,b%20c"
    assert expand("{?v}", {"v": (1, 2)}) == "?v=1,2"


def test_newline_in_variable_name_raises_value_error():
    with pytest.raises(ValueError):
        expand("{a\n}", {"a\n": 1})
    with pytest.raises(ValueError):
        expand("{?a\n}", {"a\n": 1})


def test_kept_percent_triplets_are_uppercased():
    assert expand("{+v}", {"v": "a%2fb"}) == "a%2Fb"
