import base64
import hashlib
import hmac
import struct

import pytest

from src.solution import BadSignature, ExpiredSignature, sign_cookie, unsign_cookie


def test_worked_example():
    c = sign_cookie("user=42", b"k", 1000)
    assert unsign_cookie(c, b"k", 1060, max_age=60) == "user=42"
    with pytest.raises(ExpiredSignature):
        unsign_cookie(c, b"k", 1061, max_age=60)
    with pytest.raises(BadSignature):
        unsign_cookie(c, b"x", 1000)


def test_malformed_cookies_raise_bad_signature():
    c = sign_cookie("v", b"k", 1)
    for bad in ("a.b", "a.b.c.d", "!!!.b.c", c[:-1] + ("A" if c[-1] != "A" else "B"), "aGk.YQ.c"):
        with pytest.raises(BadSignature):
            unsign_cookie(bad, b"k", 1)


def test_max_age_boundary_is_inclusive():
    c = sign_cookie("v", b"k", 100)
    assert unsign_cookie(c, b"k", 110, max_age=10) == "v"
    with pytest.raises(ExpiredSignature):
        unsign_cookie(c, b"k", 111, max_age=10)
    assert unsign_cookie(c, b"k", 100, max_age=0) == "v"


def test_tampered_value_is_rejected():
    c = sign_cookie("user=42", b"k", 1)
    parts = c.split(".")
    parts[0] = base64.urlsafe_b64encode(b"user=43").decode().rstrip("=")
    with pytest.raises(BadSignature):
        unsign_cookie(".".join(parts), b"k", 1)


def test_exception_hierarchy():
    assert issubclass(BadSignature, ValueError)
    assert issubclass(ExpiredSignature, ValueError)


def test_signature_has_no_padding_characters():
    assert "=" not in sign_cookie("some value", b"k", 123456)


def test_bool_max_age_is_rejected():
    secret = b"k" * 32
    cookie = sign_cookie("x", secret, now=1000)
    with pytest.raises(ValueError):
        unsign_cookie(cookie, secret, now=1000, max_age=True)


def test_bytearray_secret_raises_type_error():
    c = sign_cookie("v", b"k", 1)
    with pytest.raises(TypeError):
        sign_cookie("v", bytearray(b"k"), 1)
    with pytest.raises(TypeError):
        unsign_cookie(c, bytearray(b"k"), 1)
