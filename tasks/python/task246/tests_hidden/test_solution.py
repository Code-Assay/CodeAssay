import pytest

from src.solution import expand


def test_worked_examples():
    assert expand("/users/{id}{?page,sort}", {"id": "a b", "page": 2}) == "/users/a%20b?page=2"
    assert expand("{+path}/x", {"path": "/a/b"}) == "/a/b/x"


def test_unbalanced_braces_raise_value_error():
    with pytest.raises(ValueError):
        expand("/a/{id", {"id": 1})
    with pytest.raises(ValueError):
        expand("/a/id}", {"id": 1})


def test_list_values_join_with_commas():
    assert expand("{list}", {"list": ["red", "green blue"]}) == "red,green%20blue"


def test_query_expansion_with_none_and_missing():
    assert expand("/p{?a,b,c}", {"a": None, "b": "x y", "c": 0}) == "/p?b=x%20y&c=0"
    assert expand("/p{?a}", {}) == "/p"


def test_reserved_expansion_keeps_percent_triplets_and_encodes_others():
    assert expand("{+v}", {"v": "a%20b c"}) == "a%20b%20c"
    assert expand("{+v}", {"v": "50%"}) == "50%25"


def test_literal_text_is_copied_and_unreserved_kept():
    assert expand("/a-b/{v}", {"v": "x.y_z~"}) == "/a-b/x.y_z~"


def test_numbers_and_empty_string_values():
    assert expand("{n}", {"n": 3.5}) == "3.5"
    assert expand("{e}", {"e": ""}) == ""
    assert expand("{?e}", {"e": ""}) == "?e="


def test_tuple_values_expand_like_lists():
    assert expand("{v}", {"v": ("a", "b c")}) == "a,b%20c"
    assert expand("{?v}", {"v": (1, 2)}) == "?v=1,2"


def test_kept_percent_triplets_are_uppercased():
    assert expand("{+v}", {"v": "a%2fb"}) == "a%2Fb"
