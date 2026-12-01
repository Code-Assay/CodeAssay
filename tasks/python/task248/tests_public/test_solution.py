import pytest

from src.solution import decode_component, encode_component


def test_path_keeps_sub_delims_colon_and_at():
    assert encode_component("a:b@c!d=e&f", "path") == "a:b@c!d=e&f"
    assert encode_component("a/b?c#d", "path") == "a%2Fb%3Fc%23d"


def test_query_encodes_ampersand_plus_equals_but_keeps_slash_and_question():
    assert encode_component("a&b+c=d", "query") == "a%26b%2Bc%3Dd"
    assert encode_component("/x?y", "query") == "/x?y"


def test_bad_percent_escape_raises_value_error():
    for bad in ("%2", "%zz", "%", "abc%4"):
        with pytest.raises(ValueError):
            decode_component(bad, "path")


def test_invalid_utf8_after_decoding_raises_value_error():
    with pytest.raises(ValueError):
        decode_component("%FF%FE", "query")


def test_non_str_input_raises_type_error():
    with pytest.raises(TypeError):
        encode_component(b"x", "path")
    with pytest.raises(TypeError):
        decode_component(None, "path")


def test_decode_is_permissive_for_literals():
    assert decode_component("a b/c?d#e", "path") == "a b/c?d#e"
