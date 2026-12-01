import hashlib
import hmac

import pytest

from src.solution import sign_webhook, verify_webhook

SECRET = b"whsec"


def test_signature_layout():
    h = sign_webhook(b"payload", SECRET, 42)
    expected = hmac.new(SECRET, b"42.payload", hashlib.sha256).hexdigest()
    assert h == f"t=42,v1={expected}"


def test_tolerance_window_both_directions():
    h = sign_webhook(b"b", SECRET, 1000)
    assert verify_webhook(h, b"b", SECRET, 700) is True
    assert verify_webhook(h, b"b", SECRET, 699) is False
    assert verify_webhook(h, b"b", SECRET, 1000, tolerance=0) is True
    assert verify_webhook(h, b"b", SECRET, 1001, tolerance=0) is False


def test_verify_type_and_value_errors():
    with pytest.raises(TypeError):
        verify_webhook(None, b"b", SECRET, 0)
    with pytest.raises(TypeError):
        verify_webhook("t=1,v1=a", "b", SECRET, 0)
    with pytest.raises(ValueError):
        verify_webhook("t=1,v1=a", b"b", SECRET, 0, tolerance=-1)
    with pytest.raises(ValueError):
        verify_webhook("t=1,v1=a", b"b", SECRET, 0, tolerance=True)


def test_whitespace_and_unknown_keys_are_tolerated():
    h = sign_webhook(b"b", SECRET, 1000)
    sig = h.split(",")[1].split("=")[1]
    header = f" t = 1000 , v0=old , {'v1'} = {sig} , extra=1"
    assert verify_webhook(header, b"b", SECRET, 1000) is True


def test_timestamp_in_signature_is_bound():
    h = sign_webhook(b"b", SECRET, 1000)
    sig = h.split(",")[1]
    assert verify_webhook(f"t=1001,{sig}", b"b", SECRET, 1001) is False


def test_pairs_without_equals_are_skipped_not_fatal():
    body, secret = b'{"ok": true}', b"s" * 16
    header = sign_webhook(body, secret, 1000)
    assert verify_webhook("junk," + header, body, secret, 1000) is True
    assert verify_webhook(header + ",trailing", body, secret, 1000) is True


def test_huge_timestamp_strings_do_not_raise():
    assert verify_webhook("t=" + "9" * 5000 + ",v1=ab", b"x", b"s", 1) is False
