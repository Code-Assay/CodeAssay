import pytest

from src.solution import expand


def test_rule01_text_outside_braces_is_copied_unchanged():
    """Rule 1: Text outside braces is copied unchanged"""
    assert expand("a b/{v}/c d", {"v": "x"}) == "a b/x/c d"
    assert expand("é{v}ü", {"v": 1}) == "é1ü"
    assert expand('<"{v}">', {"v": "k"}) == '<"k">'


def test_rule03_simple_expansion_encodes_reserved_characters():
    """Rule 3: percent-encoded [...] keeping only the unreserved characters A-Z, a-z, 0-9, '-', '.', '_', '~'"""
    assert expand("{v}", {"v": "1/2"}).upper() == "1%2F2"
    assert expand("{v}", {"v": "3&4@5"}) == "3%264%405"
    assert expand("{v}", {"v": "6$7!8"}) == "6%247%218"


def test_rule04_characters_outside_ascii_are_encoded_as_utf8_bytes():
    """Rule 4: percent-encoded as UTF-8"""
    assert expand("{v}", {"v": "ñ"}).upper() == "%C3%B1"
    assert expand("{v}", {"v": "€5"}).upper() == "%E2%82%AC5"
    assert expand("{+v}", {"v": "ü/"}).upper() == "%C3%BC/"


def test_rule08_expanded_variables_are_joined_by_commas():
    """Rule 8: the expanded variables are joined by commas"""
    assert expand("{x,y}", {"x": "p", "y": "q"}) == "p,q"
    assert expand("/{first,second,third}", {"first": 7, "second": "b c", "third": "z"}) == "/7,b%20c,z"
    assert expand("{+x,y}", {"x": "/p", "y": "/q"}) == "/p,/q"


def test_rule09_missing_variable_contributes_nothing():
    """Rule 9: a variable that is missing from variables [...] contributes nothing"""
    assert expand("/items/{id}", {}) == "/items/"
    assert expand("x{gone}y", {"other": 1}) == "xy"
    assert expand("{+gone}", {"here": "v"}) == ""


def test_rule10_none_value_contributes_nothing():
    """Rule 10: or whose value is None contributes nothing"""
    assert expand("/items/{id}", {"id": None}) == "/items/"
    assert expand("x{+v}y", {"v": None}) == "xy"


def test_rule11_no_comma_for_a_variable_that_is_not_present():
    """Rule 11: and the commas between contributions are only those between present variables"""
    assert expand("{x,y,z}", {"y": "m", "z": "n"}) == "m,n"
    assert expand("{x,y,z}", {"x": "k", "y": None}) == "k"
    assert expand("{x,y,z}", {"x": 1, "y": None, "z": 3}) == "1,3"


def test_rule19_query_values_are_encoded_as_in_simple_expansion():
    """Rule 19: each value encoded as in simple expansion"""
    assert expand("{?q}", {"q": "a&b"}) == "?q=a%26b"
    assert expand("{?next}", {"next": "#top"}) == "?next=%23top"
    assert expand("{?mail,n}", {"mail": "me@host", "n": "$1"}) == "?mail=me%40host&n=%241"


def test_rule21_percent_encoding_uses_uppercase_hexadecimal():
    """Rule 21: Percent-encoding uses uppercase hexadecimal"""
    assert expand("{v}", {"v": "a:b"}) == "a%3Ab"
    assert expand("{v}", {"v": "x;y,z"}) == "x%3By%2Cz"
    assert expand("{?q}", {"q": "[k]"}) == "?q=%5Bk%5D"


def test_rule24_empty_expression_raises_value_error():
    """Rule 24: Errors raise ValueError: [...] an empty expression '{}'"""
    with pytest.raises(ValueError):
        expand("/a{}/b", {"a": 1})
    with pytest.raises(ValueError):
        expand("{x}{}", {"x": 1})


def test_rule25_other_operator_raises_value_error():
    """Rule 25: Errors raise ValueError: [...] an operator other than '+' and '?'"""
    for template in ("{/seg}", "{;p}", "{.ext}", "{&q}"):
        with pytest.raises(ValueError):
            expand(template, {"seg": "a", "p": "b", "ext": "c", "q": "d"})


def test_rule26_empty_variable_name_raises_value_error():
    """Rule 26: Errors raise ValueError: [...] an empty variable name"""
    for template in ("{a,,b}", "{,b}", "{?a,}"):
        with pytest.raises(ValueError):
            expand(template, {"a": 1, "b": 2})


def test_rule27_variable_name_with_another_character_raises_value_error():
    """Rule 27: Errors raise ValueError: [...] or a variable name containing characters other than ASCII letters, digits, and underscore"""
    for template in ("{a.b}", "{a b}", "{count:3}", "{list*}", "{?x,y!}", "{id\n}"):
        with pytest.raises(ValueError):
            expand(template, {"a": 1, "x": 2})


def test_rule28_letter_outside_ascii_in_variable_name_raises_value_error():
    """Rule 28: ASCII letters"""
    for name in ("é", "naïve", "名前"):
        with pytest.raises(ValueError):
            expand("{" + name + "}", {name: 1})
