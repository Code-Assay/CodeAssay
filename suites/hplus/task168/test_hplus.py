import pytest

from src.solution import parse_content_type


def test_rule02_semicolon_inside_a_quoted_string_does_not_split():
    """Rule 2: but ';' characters INSIDE a double-quoted string do NOT split (quoted strings are honored)"""
    assert parse_content_type('text/plain; title="one;two;three"; q=1') == (
        "text/plain",
        {"title": "one;two;three", "q": "1"},
    )
    assert parse_content_type('application/x-demo; a="x; y"') == (
        "application/x-demo",
        {"a": "x; y"},
    )


def test_rule06_empty_type_raises_value_error():
    """Rule 6: non-empty type [...] (else ValueError)"""
    with pytest.raises(ValueError):
        parse_content_type("/html")
    with pytest.raises(ValueError):
        parse_content_type("/json; charset=utf-8")


def test_rule07_empty_subtype_raises_value_error():
    """Rule 7: non-empty [...] subtype (else ValueError)"""
    with pytest.raises(ValueError):
        parse_content_type("image/")
    with pytest.raises(ValueError):
        parse_content_type("audio/; rate=8000")


def test_rule14_unquoted_value_keeps_its_case():
    """Rule 14: otherwise taken verbatim (an unquoted token value keeps its original case)"""
    assert parse_content_type("text/csv; header=Present; delim=TAB") == (
        "text/csv",
        {"header": "Present", "delim": "TAB"},
    )


def test_rule15_empty_field_from_doubled_semicolon_is_skipped():
    """Rule 15: Empty fields produced by doubled [...] ';' are skipped"""
    assert parse_content_type("text/css;;media=print") == ("text/css", {"media": "print"})
    assert parse_content_type("text/css; a=1;; b=2") == ("text/css", {"a": "1", "b": "2"})


def test_rule16_empty_field_from_trailing_semicolon_is_skipped():
    """Rule 16: Empty fields produced by [...] trailing ';' are skipped"""
    assert parse_content_type("image/png;") == ("image/png", {})
    assert parse_content_type("text/xml; version=1.0;") == ("text/xml", {"version": "1.0"})


def test_rule22_worked_example():
    '''Rule 22: Example: parse_content_type('Text/HTML; Charset="UTF-8"; boundary=--x') -> ('text/html', {'charset': 'UTF-8', 'boundary': '--x'}); parse_content_type('multipart/form-data; name="a;b"') -> ('multipart/form-data', {'name': 'a;b'})'''
    assert parse_content_type('Text/HTML; Charset="UTF-8"; boundary=--x') == (
        "text/html",
        {"charset": "UTF-8", "boundary": "--x"},
    )
    assert parse_content_type('multipart/form-data; name="a;b"') == (
        "multipart/form-data",
        {"name": "a;b"},
    )
