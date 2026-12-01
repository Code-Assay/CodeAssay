import base64

import pytest

from src.solution import extract_bearer, parse_authorization, parse_basic


def _b64(text: str) -> str:
    return base64.b64encode(text.encode("utf-8")).decode("ascii")


def test_example_from_description():
    assert extract_bearer("Bearer abc.def") == "abc.def"
    assert parse_basic("Basic dXNlcjpwYXNz") == ("user", "pass")
    assert parse_authorization("Digest x") == ("digest", "x")


def test_none_and_empty_header_raise_value_error():
    with pytest.raises(ValueError):
        parse_authorization(None)
    with pytest.raises(ValueError):
        parse_authorization("")
    with pytest.raises(ValueError):
        extract_bearer(None)


def test_extract_bearer_rejects_other_schemes():
    with pytest.raises(ValueError):
        extract_bearer("Basic dXNlcjpwYXNz")
    with pytest.raises(ValueError):
        extract_bearer("Bearer2 abc")


def test_parse_basic_bad_base64_raises_value_error():
    with pytest.raises(ValueError):
        parse_basic("Basic dXNlcjpwYXNz!")
    with pytest.raises(ValueError):
        parse_basic("Basic dXNlcjpwYXN")


def test_parse_basic_allows_empty_user_or_password():
    assert parse_basic("Basic " + _b64(":pass")) == ("", "pass")
    assert parse_basic("Basic " + _b64("user:")) == ("user", "")
    assert parse_basic("Basic " + _b64(":")) == ("", "")


def test_token_with_every_allowed_character():
    token = "aZ09-._~+/=="
    assert extract_bearer("Bearer " + token) == token
    assert parse_authorization("Bearer " + token) == ("bearer", token)


def test_parse_basic_invalid_utf8_raises_value_error():
    encoded = base64.b64encode(b"\xff\xfe:x").decode("ascii")
    with pytest.raises(ValueError):
        parse_basic("Basic " + encoded)


def test_bearer_token_with_trailing_newline_or_control_character_is_rejected():
    for bad in ("Bearer abc\n", "Bearer abc\r", "Bearer ab\x00c", "Bearer abc\n="):
        with pytest.raises(ValueError):
            extract_bearer(bad)
