import hashlib
import hmac

import pytest

from src.solution import KeyRing


def test_rule08_secret_of_another_type_raises_type_error():
    """Rule 8: TypeError for a secret of any other type"""
    k = KeyRing()
    for bad in (7, (1, 2), "s3cret"):
        with pytest.raises(TypeError):
            k.add_key(3, bad)


def test_rule10_retire_of_unknown_version_raises_key_error():
    """Rule 10: KeyError when unknown"""
    k = KeyRing()
    k.add_key(4, b"four")
    with pytest.raises(KeyError):
        k.retire(5)
    with pytest.raises(KeyError):
        KeyRing().retire(1)


def test_rule11_second_retire_changes_nothing():
    """Rule 11: retiring twice is a no-op"""
    k = KeyRing()
    k.add_key(4, b"four")
    k.add_key(6, b"six")
    k.retire(4)
    active = list(k.active_versions())
    registered = list(k.all_versions())
    k.retire(4)
    assert list(k.active_versions()) == active
    assert list(k.all_versions()) == registered


def test_rule13_rotate_rejects_what_add_key_rejects():
    """Rule 13: adds the key like add_key"""
    k = KeyRing()
    k.add_key(3, b"three")
    with pytest.raises(ValueError):
        k.rotate(3, b"again")
    with pytest.raises(ValueError):
        k.rotate(2 ** 32, b"x")
    with pytest.raises(ValueError):
        k.rotate(4, b"")


def test_rule14_lower_version_added_later_is_not_current():
    """Rule 14: current() returns the highest [...] version"""
    k = KeyRing()
    k.add_key(20, b"twenty")
    k.rotate(10, b"ten")
    assert k.current() == 20
    k.add_key(15, b"fifteen")
    assert k.current() == 20
    k.rotate(30, b"thirty")
    assert k.current() == 30


def test_rule15_retired_version_is_not_current():
    """Rule 15: current() returns the [...] active version"""
    k = KeyRing()
    k.add_key(10, b"ten")
    k.add_key(20, b"twenty")
    k.add_key(30, b"thirty")
    k.retire(30)
    assert k.current() == 20
    k.retire(20)
    assert k.current() == 10


def test_rule17_sign_returns_bytes():
    """Rule 17: sign(message: bytes) -> bytes"""
    k = KeyRing()
    k.add_key(1, b"key")
    assert isinstance(k.sign(b"data"), bytes)
    assert isinstance(k.sign(bytearray(b"data")), bytes)


def test_rule19_version_is_followed_by_hmac_sha256_under_the_current_key():
    """Rule 19: followed by HMAC-SHA256 of message under that key"""
    k = KeyRing()
    k.add_key(2, b"first-key")
    k.add_key(9, b"second-key")
    sig = k.sign(b"payload-1")
    assert bytes(sig[4:]) == hmac.new(b"second-key", b"payload-1", hashlib.sha256).digest()
    other = KeyRing()
    other.add_key(1, b"\x00\xff")
    assert bytes(other.sign(b"")[4:]) == hmac.new(b"\x00\xff", b"", hashlib.sha256).digest()


def test_rule21_other_types_of_message_and_signature_raise_type_error():
    """Rule 21: any other type raises TypeError"""
    k = KeyRing()
    k.add_key(5, b"key-five")
    sig = k.sign(b"payload")
    with pytest.raises(TypeError):
        k.sign("payload")
    with pytest.raises(TypeError):
        k.sign(1234)
    with pytest.raises(TypeError):
        k.verify("payload", sig)
    with pytest.raises(TypeError):
        k.verify(1234, sig)
    with pytest.raises(TypeError):
        k.verify(b"payload", sig.hex())


def test_rule23_signature_of_a_few_bytes_returns_false():
    """Rule 23: returns False when the signature is shorter than 36 bytes"""
    k = KeyRing()
    k.add_key(1, b"key")
    sig = k.sign(b"data")
    assert k.verify(b"data", b"") is False
    assert k.verify(b"data", sig[:3]) is False
    assert k.verify(b"data", sig[:20]) is False


def test_rule28_active_versions_leave_out_retired_keys():
    """Rule 28: active_versions() -> [...] active versions"""
    k = KeyRing()
    for version in (11, 12, 13):
        k.add_key(version, b"s")
    assert sorted(k.active_versions()) == [11, 12, 13]
    k.retire(12)
    assert sorted(k.active_versions()) == [11, 13]
    k.retire(13)
    assert sorted(k.active_versions()) == [11]


def test_rule29_active_versions_are_sorted():
    """Rule 29: sorted active versions"""
    k = KeyRing()
    for version in (40, 7, 300, 21):
        k.add_key(version, b"s")
    assert list(k.active_versions()) == [7, 21, 40, 300]
    k.retire(21)
    assert list(k.active_versions()) == [7, 40, 300]


def test_rule30_all_versions_hold_retired_keys():
    """Rule 30: all_versions() -> [...] registered versions"""
    k = KeyRing()
    for version in (11, 12, 13):
        k.add_key(version, b"s")
    k.retire(12)
    k.retire(13)
    assert sorted(k.all_versions()) == [11, 12, 13]


def test_rule31_all_versions_are_sorted():
    """Rule 31: sorted registered versions"""
    k = KeyRing()
    for version in (40, 7, 300, 21):
        k.add_key(version, b"s")
    k.retire(300)
    assert list(k.all_versions()) == [7, 21, 40, 300]
