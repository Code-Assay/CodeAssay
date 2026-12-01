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


def test_signature_layout():
    h = sign_webhook(b"payload", SECRET, 42)
    expected = hmac.new(SECRET, b"42.payload", hashlib.sha256).hexdigest()
    assert h == f"t=42,v1={expected}"


def test_type_errors_on_sign():
    with pytest.raises(TypeError):
        sign_webhook("text", SECRET, 1)
    with pytest.raises(TypeError):
        sign_webhook(b"x", "secret", 1)
    with pytest.raises(TypeError):
        sign_webhook(b"x", SECRET, True)
    with pytest.raises(TypeError):
        sign_webhook(b"x", SECRET, 1.5)


def test_tolerance_window_both_directions():
    h = sign_webhook(b"b", SECRET, 1000)
    assert verify_webhook(h, b"b", SECRET, 700) is True
    assert verify_webhook(h, b"b", SECRET, 699) is False
    assert verify_webhook(h, b"b", SECRET, 1000, tolerance=0) is True
    assert verify_webhook(h, b"b", SECRET, 1001, tolerance=0) is False


def test_malformed_headers_return_false():
    h = sign_webhook(b"b", SECRET, 1000)
    sig = h.split(",")[1]
    for bad in ("", "v1=abc", "t=abc," + sig, "t=-5," + sig, "t=1000", "junk,t=1000,v1=zzz", "t=1000,v1="):
        assert verify_webhook(bad, b"b", SECRET, 1000) is False


def test_verify_type_and_value_errors():
    with pytest.raises(TypeError):
        verify_webhook(None, b"b", SECRET, 0)
    with pytest.raises(TypeError):
        verify_webhook("t=1,v1=a", "b", SECRET, 0)
    with pytest.raises(ValueError):
        verify_webhook("t=1,v1=a", b"b", SECRET, 0, tolerance=-1)
    with pytest.raises(ValueError):
        verify_webhook("t=1,v1=a", b"b", SECRET, 0, tolerance=True)


def test_body_change_is_detected():
    h = sign_webhook(b"original", SECRET, 5)
    assert verify_webhook(h, b"original", SECRET, 5) is True
    assert verify_webhook(h, b"originaL", SECRET, 5) is False


def test_whitespace_and_unknown_keys_are_tolerated():
    h = sign_webhook(b"b", SECRET, 1000)
    sig = h.split(",")[1].split("=")[1]
    header = f" t = 1000 , v0=old , {'v1'} = {sig} , extra=1"
    assert verify_webhook(header, b"b", SECRET, 1000) is True


def test_multiple_v1_values_any_match():
    h = sign_webhook(b"b", SECRET, 1000)
    sig = h.split(",")[1]
    assert verify_webhook(f"t=1000,v1=00,v1=11,{sig}", b"b", SECRET, 1000) is True
    assert verify_webhook("t=1000,v1=00,v1=11", b"b", SECRET, 1000) is False


def test_timestamp_in_signature_is_bound():
    h = sign_webhook(b"b", SECRET, 1000)
    sig = h.split(",")[1]
    assert verify_webhook(f"t=1001,{sig}", b"b", SECRET, 1001) is False


def test_bytearray_inputs_accepted():
    h = sign_webhook(bytearray(b"b"), bytearray(SECRET), 7)
    assert verify_webhook(h, bytearray(b"b"), bytearray(SECRET), 7) is True


def test_pairs_without_equals_are_skipped_not_fatal():
    body, secret = b'{"ok": true}', b"s" * 16
    header = sign_webhook(body, secret, 1000)
    assert verify_webhook("junk," + header, body, secret, 1000) is True
    assert verify_webhook(header + ",trailing", body, secret, 1000) is True


def test_non_ascii_header_fields_return_false_and_bool_tolerance_is_rejected():
    assert verify_webhook("t=1,v1=\u00e9", b"x", b"s", 1) is False
    assert verify_webhook("t=\u00b2,v1=00", b"x", b"s", 2) is False
    with pytest.raises(ValueError):
        verify_webhook("t=1,v1=00", b"x", b"s", 1, tolerance=True)


def test_huge_timestamp_strings_do_not_raise():
    assert verify_webhook("t=" + "9" * 5000 + ",v1=ab", b"x", b"s", 1) is False
