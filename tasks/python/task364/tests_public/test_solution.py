import hashlib
import hmac

import pytest

from src.solution import KeyRing


def test_signature_layout():
    k = KeyRing()
    k.add_key(7, b"secret")
    sig = k.sign(b"hello")
    assert sig == b"\x00\x00\x00\x07" + hmac.new(b"secret", b"hello", hashlib.sha256).digest()
    assert len(sig) == 36


def test_current_is_highest_active_not_highest_registered():
    k = KeyRing()
    k.add_key(1, b"a")
    k.add_key(3, b"c")
    k.add_key(2, b"b")
    assert k.current() == 3
    k.retire(3)
    assert k.current() == 2
    assert k.active_versions() == [1, 2] and k.all_versions() == [1, 2, 3]


def test_retire_unknown_and_twice():
    k = KeyRing()
    with pytest.raises(KeyError):
        k.retire(9)
    k.add_key(1, b"a")
    k.retire(1)
    k.retire(1)
    assert k.active_versions() == []


def test_type_errors_on_sign_and_verify():
    k = KeyRing()
    k.add_key(1, b"a")
    with pytest.raises(TypeError):
        k.sign("text")
    with pytest.raises(TypeError):
        k.verify("m", b"x" * 36)
    with pytest.raises(TypeError):
        k.verify(b"m", "x" * 36)


def test_rotation_keeps_old_signatures_valid_and_new_signatures_use_new_key():
    k = KeyRing()
    k.add_key(1, b"a")
    old = k.sign(b"m")
    k.rotate(2, b"b")
    new = k.sign(b"m")
    assert old != new and k.verify(b"m", old) and k.verify(b"m", new)
    assert new[4:] == hmac.new(b"b", b"m", hashlib.sha256).digest()


def test_version_must_fit_four_bytes_and_a_lower_rotation_is_not_current():
    k = KeyRing()
    k.add_key(0xFFFFFFFF, b"top")
    assert k.sign(b"m")[:4] == b"\xff\xff\xff\xff"
    with pytest.raises(ValueError):
        k.add_key(2 ** 32, b"x")
    with pytest.raises(ValueError):
        k.rotate(0, b"x")
    k.rotate(7, b"low")
    assert k.current() == 0xFFFFFFFF
