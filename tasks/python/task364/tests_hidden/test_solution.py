import hashlib
import hmac

import pytest

from src.solution import KeyRing


def test_worked_example():
    k = KeyRing()
    k.add_key(1, b"a")
    s1 = k.sign(b"m")
    k.rotate(2, b"b")
    assert k.verify(b"m", s1) is True
    k.retire(1)
    assert k.verify(b"m", s1) is True
    assert k.sign(b"m")[:4] == b"\x00\x00\x00\x02"


def test_invalid_versions_and_secrets():
    k = KeyRing()
    for bad in (0, -1, True, "1"):
        with pytest.raises(ValueError):
            k.add_key(bad, b"x")
    with pytest.raises(TypeError):
        k.add_key(1, "x")
    with pytest.raises(ValueError):
        k.add_key(1, b"")
    k.add_key(1, b"x")
    with pytest.raises(ValueError):
        k.add_key(1, b"y")


def test_no_active_key_raises_runtime_error():
    k = KeyRing()
    with pytest.raises(RuntimeError):
        k.current()
    k.add_key(1, b"a")
    k.retire(1)
    with pytest.raises(RuntimeError):
        k.sign(b"m")


def test_verify_rejects_tampering_short_and_unknown_version():
    k = KeyRing()
    k.add_key(1, b"a")
    sig = k.sign(b"m")
    assert k.verify(b"m", sig) is True
    assert k.verify(b"n", sig) is False
    assert k.verify(b"m", sig[:35]) is False
    assert k.verify(b"m", b"\x00\x00\x00\x09" + sig[4:]) is False
    tampered = bytearray(sig)
    tampered[10] ^= 1
    assert k.verify(b"m", bytes(tampered)) is False


def test_extra_bytes_after_signature_are_ignored():
    k = KeyRing()
    k.add_key(1, b"a")
    assert k.verify(b"m", k.sign(b"m") + b"trailing") is True


def test_bytearray_inputs_accepted():
    k = KeyRing()
    k.add_key(1, bytearray(b"a"))
    sig = k.sign(bytearray(b"m"))
    assert k.verify(bytearray(b"m"), bytearray(sig)) is True
