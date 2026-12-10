import pytest

from src.solution import decode_component, encode_component


def test_rule04_path_keeps_every_sub_delimiter():
    """Rule 4: kind 'path' keeps [...] the sub-delimiters !$&'()*+,;="""
    assert encode_component("!$&'()*+,;=", "path") == "!$&'()*+,;="
    assert encode_component("x(1)*y;z,w$", "path") == "x(1)*y;z,w$"


def test_rule05_path_keeps_colon_and_at_sign():
    """Rule 5: and the characters ':' and '@'"""
    assert encode_component("user@host:8080", "path") == "user@host:8080"
    assert encode_component("@:", "path") == "@:"


def test_rule06_query_keeps_the_other_sub_delimiters():
    """Rule 6: kind 'query' keeps [...] plus the sub-delimiters"""
    assert encode_component("!$'()*,;", "query") == "!$'()*,;"
    assert encode_component("f(x)*2;k,v!", "query") == "f(x)*2;k,v!"


def test_rule07_query_encodes_ampersand_plus_and_equals():
    """Rule 7: except '&', '+', and '='"""
    assert encode_component("&", "query") == "%26"
    assert encode_component("+", "query") == "%2B"
    assert encode_component("=", "query") == "%3D"
    assert encode_component("k=v&n=1+2", "query") == "k%3Dv%26n%3D1%2B2"


def test_rule13_text_that_is_not_a_str_raises_type_error():
    """Rule 13: non-str text raises TypeError"""
    for bad in (b"abc", 12, None, ["a"]):
        with pytest.raises(TypeError):
            encode_component(bad, "query")


def test_rule19_percent_without_two_hex_digits_raises_value_error():
    """Rule 19: a '%' not followed by two hexadecimal digits raises ValueError"""
    for bad in ("100%", "%G1", "%1g", "50% off", "%%41", "%+1"):
        for kind in ("path", "query", "form"):
            with pytest.raises(ValueError):
                decode_component(bad, kind)


def test_rule20_bytes_that_are_not_utf8_raise_value_error():
    """Rule 20: invalid UTF-8 raises ValueError"""
    for bad in ("%FF", "%C3", "a%80b", "%E2%82", "%C3%28"):
        for kind in ("path", "form"):
            with pytest.raises(ValueError):
                decode_component(bad, kind)
