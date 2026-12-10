import hashlib
import hmac

import pytest

from src.solution import sign_url, verify_url


def test_rule01_percent_escapes_in_the_query_are_not_decoded():
    """Rule 1: each of the form name=value with no decoding"""
    canonical = "/get?expires=1893456000&name=a%20b&tag=%2Fx|1893456000"
    expected = hmac.new(b"secret-1", canonical.encode("utf-8"), hashlib.sha256).hexdigest()
    signed = sign_url("https://files.example.org/get?name=a%20b&tag=%2Fx", b"secret-1", 1893456000)
    assert signed.rsplit("sig=", 1)[1] == expected
    assert verify_url(signed, b"secret-1", 1893456000) is True
    assert verify_url(signed.replace("tag=%2Fx", "tag=/x"), b"secret-1", 1893456000) is False


def test_rule10_canonical_string_is_encoded_as_utf8():
    """Rule 10: UTF-8"""
    canonical = "/café?expires=5&name=中文|5"
    expected = hmac.new(b"key", canonical.encode("utf-8"), hashlib.sha256).hexdigest()
    signed = sign_url("https://h/café?name=中文", b"key", 5)
    assert signed.rsplit("sig=", 1)[1] == expected


def test_rule13_url_without_query_gets_a_question_mark():
    '''Rule 13: and with "?" otherwise'''
    assert sign_url("https://cdn.test/img/logo.png", b"key", 99).startswith("https://cdn.test/img/logo.png?expires=99&sig=")
    assert sign_url("http://localhost:8080/dl", b"x", 0).startswith("http://localhost:8080/dl?expires=0&sig=")


def test_rule15_sign_url_secret_that_is_not_bytes_raises_type_error():
    """Rule 15: It raises TypeError if `secret` is not bytes or bytearray"""
    with pytest.raises(TypeError):
        sign_url("https://h/p?x=1", "secret", 10)
    with pytest.raises(TypeError):
        sign_url("https://h/p?x=1", None, 10)
    with pytest.raises(TypeError):
        sign_url("https://h/p?x=1", 7, 10)


def test_rule16_negative_expires_at_raises_value_error():
    """Rule 16: and ValueError if `expires_at` is negative"""
    with pytest.raises(ValueError):
        sign_url("https://h/p", b"key", -5)
    with pytest.raises(ValueError):
        sign_url("https://h/p?a=1", b"key", -1700000000)


def test_rule17_missing_expires_or_sig_piece_returns_false():
    """Rule 17: returns False when the expires or sig piece is missing"""
    signed = sign_url("https://h/dl?id=7", b"key", 500)
    assert verify_url(signed, b"key", 100) is True
    assert verify_url(signed.rsplit("&sig=", 1)[0], b"key", 100) is False
    assert verify_url(signed.replace("&expires=500", ""), b"key", 100) is False
    assert verify_url("https://h/dl", b"key", 100) is False


def test_rule18_repeated_expires_or_sig_piece_returns_false():
    """Rule 18: or appears more than once"""
    signed = sign_url("https://h/dl?id=7", b"key", 500)
    sig = signed.rsplit("sig=", 1)[1]
    assert verify_url(signed, b"key", 100) is True
    assert verify_url(signed + "&sig=" + sig, b"key", 100) is False
    assert verify_url(signed + "&expires=500", b"key", 100) is False


def test_rule20_expires_of_more_than_20_digits_returns_false():
    """Rule 20: at most 20 [...] (longer digit strings return False rather than being converted)"""
    for expires in ("1" + "0" * 20, "0" * 20 + "1"):
        canonical = "/p?expires=" + expires + "|" + expires
        sig = hmac.new(b"k", canonical.encode("utf-8"), hashlib.sha256).hexdigest()
        assert verify_url("https://h/p?expires=" + expires + "&sig=" + sig, b"k", 0) is False
    twenty = "9" * 20
    canonical = "/p?expires=" + twenty + "|" + twenty
    sig = hmac.new(b"k", canonical.encode("utf-8"), hashlib.sha256).hexdigest()
    assert verify_url("https://h/p?expires=" + twenty + "&sig=" + sig, b"k", 0) is True


def test_rule27_verify_url_secret_that_is_not_bytes_raises_type_error():
    """Rule 27: it raises TypeError only when `secret` is not bytes or bytearray"""
    signed = sign_url("https://h/dl?id=7", b"key", 500)
    with pytest.raises(TypeError):
        verify_url(signed, "key", 100)
    with pytest.raises(TypeError):
        verify_url(signed, None, 100)
    assert verify_url(signed, bytearray(b"key"), 100) is True
