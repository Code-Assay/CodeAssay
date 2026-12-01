import pytest

from src.solution import decode_component, encode_component


def test_worked_examples():
    assert encode_component("a b/c?d", "query") == "a%20b/c?d"
    assert encode_component("a b/c?d", "form") == "a+b%2Fc%3Fd"
    assert encode_component("a b", "path") == "a%20b"
    assert decode_component("a+b%2Fc", "form") == "a b/c"


def test_unknown_kind_raises_value_error():
    with pytest.raises(ValueError):
        encode_component("x", "fragment")
    with pytest.raises(ValueError):
        decode_component("x", "fragment")


def test_form_encodes_tilde_and_plus_is_space():
    assert encode_component("~", "form") == "%7E"
    assert encode_component("+", "form") == "%2B"
    assert decode_component("%2B+", "form") == "+ "


def test_unicode_round_trip_uppercase_hex():
    assert encode_component("é ñ", "path") == "%C3%A9%20%C3%B1"
    assert decode_component("%c3%a9", "path") == "é"


def test_plus_is_literal_outside_form_decoding():
    assert decode_component("a+b", "path") == "a+b"
    assert decode_component("a+b", "query") == "a+b"


def test_unreserved_characters_are_never_encoded():
    text = "AZaz09-._"
    for kind in ("path", "query", "form"):
        assert encode_component(text, kind) == text
    assert encode_component("~", "path") == "~"


def test_round_trip_for_all_kinds():
    text = "name=a b&c+d/é~"
    for kind in ("path", "query", "form"):
        assert decode_component(encode_component(text, kind), kind) == text
