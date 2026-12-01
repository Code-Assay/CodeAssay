import hashlib
import hmac

import pytest

from src.solution import sign_webhook, verify_webhook

SECRET = b"whsec"


def test_worked_example():
    h = sign_webhook(b"{}", SECRET, 1000)
    assert verify_webhook(h, b"{}", SECRET, 1300) is True
    assert verify_webhook(h, b"{}", SECRET, 1301) is False
    assert verify_webhook(h, b"{}", b"other", 1000) is False
    assert verify_webhook("t=1000,v1=deadbeef," + h.split(",")[1], b"{}", SECRET, 1000) is True


def test_type_errors_on_sign():
    with pytest.raises(TypeError):
        sign_webhook("text", SECRET, 1)
    with pytest.raises(TypeError):
        sign_webhook(b"x", "secret", 1)
    with pytest.raises(TypeError):
        sign_webhook(b"x", SECRET, True)
    with pytest.raises(TypeError):
        sign_webhook(b"x", SECRET, 1.5)


def test_malformed_headers_return_false():
    h = sign_webhook(b"b", SECRET, 1000)
    sig = h.split(",")[1]
    for bad in ("", "v1=abc", "t=abc," + sig, "t=-5," + sig, "t=1000", "junk,t=1000,v1=zzz", "t=1000,v1="):
        assert verify_webhook(bad, b"b", SECRET, 1000) is False


def test_body_change_is_detected():
    h = sign_webhook(b"original", SECRET, 5)
    assert verify_webhook(h, b"original", SECRET, 5) is True
    assert verify_webhook(h, b"originaL", SECRET, 5) is False


def test_multiple_v1_values_any_match():
    h = sign_webhook(b"b", SECRET, 1000)
    sig = h.split(",")[1]
    assert verify_webhook(f"t=1000,v1=00,v1=11,{sig}", b"b", SECRET, 1000) is True
    assert verify_webhook("t=1000,v1=00,v1=11", b"b", SECRET, 1000) is False


def test_bytearray_inputs_accepted():
    h = sign_webhook(bytearray(b"b"), bytearray(SECRET), 7)
    assert verify_webhook(h, bytearray(b"b"), bytearray(SECRET), 7) is True


def test_non_ascii_header_fields_return_false_and_bool_tolerance_is_rejected():
    assert verify_webhook("t=1,v1=\u00e9", b"x", b"s", 1) is False
    assert verify_webhook("t=\u00b2,v1=00", b"x", b"s", 2) is False
    with pytest.raises(ValueError):
        verify_webhook("t=1,v1=00", b"x", b"s", 1, tolerance=True)
