import pytest

from src.solution import expand


def test_simple_expansion_encodes_reserved_characters():
    assert expand("{v}", {"v": "a/b?c"}) == "a%2Fb%3Fc"


def test_multiple_variables_joined_by_commas_skipping_missing():
    assert expand("{a,b,c}", {"a": 1, "c": 3}) == "1,3"
    assert expand("{a,b}", {}) == ""


def test_empty_expression_and_bad_operator_raise_value_error():
    with pytest.raises(ValueError):
        expand("{}", {})
    with pytest.raises(ValueError):
        expand("{#frag}", {"frag": "x"})


def test_invalid_variable_name_raises_value_error():
    with pytest.raises(ValueError):
        expand("{a-b}", {"a-b": 1})
    with pytest.raises(ValueError):
        expand("{a,}", {"a": 1})


def test_unicode_is_percent_encoded_as_utf8_uppercase():
    assert expand("{v}", {"v": "é"}) == "%C3%A9"
    assert expand("{+v}", {"v": "é/"}) == "%C3%A9/"


def test_non_str_template_raises_type_error():
    with pytest.raises(TypeError):
        expand(None, {})


def test_variable_names_may_start_with_underscore():
    assert expand("{_x}", {"_x": 1}) == "1"
    assert expand("{+_p}", {"_p": "/a"}) == "/a"


def test_newline_in_variable_name_raises_value_error():
    with pytest.raises(ValueError):
        expand("{a\n}", {"a\n": 1})
    with pytest.raises(ValueError):
        expand("{?a\n}", {"a\n": 1})
