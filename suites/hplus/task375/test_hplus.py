import base64

import pytest

from src.solution import extract_bearer, parse_authorization, parse_basic


def _b64(text: str) -> str:
    return base64.b64encode(text.encode("utf-8")).decode("ascii")


def test_rule03_header_is_split_at_the_first_run_of_spaces():
    """Rule 3: parse_authorization splits the header at its first run [...] into a scheme and a credentials part"""
    assert parse_authorization("Digest a b") == ("digest", "a b")
    assert parse_authorization("Negotiate one two three") == ("negotiate", "one two three")


def test_rule04_run_of_several_spaces_is_one_separator():
    """Rule 4: its first run of one or more spaces"""
    assert parse_authorization("Digest    x") == ("digest", "x")
    assert parse_authorization("Token  a1b2") == ("token", "a1b2")


def test_rule08_header_that_is_not_a_str_raises_value_error():
    """Rule 8: It raises ValueError when header is [...] not a str"""
    with pytest.raises(ValueError):
        parse_authorization(42)
    with pytest.raises(ValueError):
        parse_authorization(b"Bearer abc")
    with pytest.raises(ValueError):
        parse_authorization(3.5)


def test_rule10_header_without_a_space_raises_value_error():
    """Rule 10: It raises ValueError [...] when it contains no space"""
    with pytest.raises(ValueError):
        parse_authorization("Token")
    with pytest.raises(ValueError):
        parse_authorization("dXNlcjpwYXNz")


def test_rule11_empty_scheme_raises_value_error():
    """Rule 11: It raises ValueError [...] when the scheme part before the first space is empty"""
    with pytest.raises(ValueError):
        parse_authorization(" Digest x")
    with pytest.raises(ValueError):
        parse_authorization("  abc.def")


def test_rule12_empty_credentials_raise_value_error():
    """Rule 12: It raises ValueError [...] when the credentials part is empty"""
    with pytest.raises(ValueError):
        parse_authorization("Digest ")
    with pytest.raises(ValueError):
        parse_authorization("Token     ")


def test_rule15_token_of_equals_signs_only_raises_value_error():
    """Rule 15: one or more of letters, digits, '-', '.', '_', '~', '+', '/'"""
    with pytest.raises(ValueError):
        extract_bearer("Bearer ==")
    with pytest.raises(ValueError):
        extract_bearer("Bearer ====")


def test_rule16_equals_sign_before_the_end_of_the_token_raises_value_error():
    """Rule 16: followed by zero or more '='"""
    with pytest.raises(ValueError):
        extract_bearer("Bearer ab=cd")
    with pytest.raises(ValueError):
        extract_bearer("Bearer abc==d")


def test_rule19_parse_basic_rejects_other_schemes():
    """Rule 19: requires the scheme 'basic' (ValueError otherwise)"""
    with pytest.raises(ValueError):
        parse_basic("Digest " + _b64("user:pass"))
    with pytest.raises(ValueError):
        parse_basic("Basic2 " + _b64("a:b"))


def test_rule23_credentials_are_decoded_as_utf8():
    """Rule 23: decodes the bytes as UTF-8"""
    assert parse_basic("Basic " + _b64("j\u00fcrgen:p\u00e4ss")) == ("j\u00fcrgen", "p\u00e4ss")
    assert parse_basic("Basic " + _b64("\u65e5\u672c:\u8a9e")) == ("\u65e5\u672c", "\u8a9e")


def test_rule25_text_is_split_at_the_first_colon():
    """Rule 25: splits the text at its first colon into (user, password)"""
    assert parse_basic("Basic " + _b64("alice:s3:cr:et")) == ("alice", "s3:cr:et")
    assert parse_basic("Basic " + _b64("bob::")) == ("bob", ":")


def test_rule26_decoded_text_without_colon_raises_value_error():
    """Rule 26: raising ValueError when there is no colon"""
    with pytest.raises(ValueError):
        parse_basic("Basic " + _b64("nocolon"))
    with pytest.raises(ValueError):
        parse_basic("Basic " + _b64("user;secret"))
