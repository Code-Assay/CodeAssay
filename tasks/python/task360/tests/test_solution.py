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


def test_exact_layout_of_the_cookie():
    c = sign_cookie("hi", b"secret", 7)
    p0 = base64.urlsafe_b64encode(b"hi").decode().rstrip("=")
    p1 = base64.urlsafe_b64encode(struct.pack(">Q", 7)).decode().rstrip("=")
    sig = hmac.new(b"secret", f"{p0}.{p1}".encode(), hashlib.sha256).digest()
    p2 = base64.urlsafe_b64encode(sig).decode().rstrip("=")
    assert c == f"{p0}.{p1}.{p2}"


def test_malformed_cookies_raise_bad_signature():
    c = sign_cookie("v", b"k", 1)
    for bad in ("a.b", "a.b.c.d", "!!!.b.c", c[:-1] + ("A" if c[-1] != "A" else "B"), "aGk.YQ.c"):
        with pytest.raises(BadSignature):
            unsign_cookie(bad, b"k", 1)


def test_no_max_age_never_expires_and_future_timestamp_accepted():
    c = sign_cookie("v", b"k", 5000)
    assert unsign_cookie(c, b"k", 10**9) == "v"
    assert unsign_cookie(c, b"k", 0, max_age=10) == "v"


def test_max_age_boundary_is_inclusive():
    c = sign_cookie("v", b"k", 100)
    assert unsign_cookie(c, b"k", 110, max_age=10) == "v"
    with pytest.raises(ExpiredSignature):
        unsign_cookie(c, b"k", 111, max_age=10)
    assert unsign_cookie(c, b"k", 100, max_age=0) == "v"


def test_type_and_value_errors():
    with pytest.raises(TypeError):
        sign_cookie("v", "k", 1)
    with pytest.raises(TypeError):
        sign_cookie(42, b"k", 1)
    with pytest.raises(TypeError):
        unsign_cookie(None, b"k", 1)
    with pytest.raises(ValueError):
        sign_cookie("v", b"k", 1, max_age=-1)
    with pytest.raises(ValueError):
        unsign_cookie(sign_cookie("v", b"k", 1), b"k", True)


def test_tampered_value_is_rejected():
    c = sign_cookie("user=42", b"k", 1)
    parts = c.split(".")
    parts[0] = base64.urlsafe_b64encode(b"user=43").decode().rstrip("=")
    with pytest.raises(BadSignature):
        unsign_cookie(".".join(parts), b"k", 1)


def test_unicode_and_empty_values_round_trip():
    for value in ("", "héllo wörld", "a.b.c"):
        assert unsign_cookie(sign_cookie(value, b"k", 3), b"k", 3) == value


def test_exception_hierarchy():
    assert issubclass(BadSignature, ValueError)
    assert issubclass(ExpiredSignature, ValueError)


def test_different_secrets_produce_different_signatures():
    a = sign_cookie("v", b"k1", 1)
    b = sign_cookie("v", b"k2", 1)
    assert a.split(".")[:2] == b.split(".")[:2]
    assert a.split(".")[2] != b.split(".")[2]


def test_signature_has_no_padding_characters():
    assert "=" not in sign_cookie("some value", b"k", 123456)


def test_every_base64_padding_length_round_trips():
    secret = b"k" * 32
    for length in range(1, 9):
        value = "v" * length
        cookie = sign_cookie(value, secret, now=1000)
        assert unsign_cookie(cookie, secret, now=1000) == value


def test_bool_max_age_is_rejected():
    secret = b"k" * 32
    cookie = sign_cookie("x", secret, now=1000)
    with pytest.raises(ValueError):
        unsign_cookie(cookie, secret, now=1000, max_age=True)


def test_non_ascii_signature_part_raises_bad_signature():
    p0, p1, _ = sign_cookie("v", b"k", 1).split(".")
    for sig in ("\u00e9", "\u00ff" * 43):
        with pytest.raises(BadSignature):
            unsign_cookie(f"{p0}.{p1}.{sig}", b"k", 1)


def test_bytearray_secret_raises_type_error():
    c = sign_cookie("v", b"k", 1)
    with pytest.raises(TypeError):
        sign_cookie("v", bytearray(b"k"), 1)
    with pytest.raises(TypeError):
        unsign_cookie(c, bytearray(b"k"), 1)


def test_now_outside_unsigned_64_bit_range_raises_value_error():
    c = sign_cookie("v", b"k", 2**64 - 1)
    assert unsign_cookie(c, b"k", 2**64 - 1) == "v"
    for now in (-1, 2**64):
        with pytest.raises(ValueError):
            sign_cookie("v", b"k", now)
        with pytest.raises(ValueError):
            unsign_cookie(c, b"k", now)
