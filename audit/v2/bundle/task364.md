# task364: Key Rotation with Versioned Secrets

## Description

Implement class KeyRing that manages versioned HMAC keys. add_key(version: int, secret: bytes) registers an active key; version must be an int from 1 to 2**32 - 1 (bool excluded, so it fits the 4-byte signature prefix) not already registered, and secret must be non-empty bytes or bytearray (stored as bytes), otherwise ValueError (TypeError for a secret of any other type). retire(version) marks a key as retired (KeyError when unknown; retiring twice is a no-op); rotate(version, secret) adds the key like add_key; it becomes current only when its version is the highest active one, because current() returns the highest active version; current() raises RuntimeError when no active key exists. sign(message: bytes) -> bytes returns the 4-byte big-endian current version followed by HMAC-SHA256 of message under that key; message and signature may be bytes or bytearray, and any other type raises TypeError. verify(message: bytes, signature: bytes) -> bool returns False when the signature is shorter than 36 bytes, when its version is unknown, or when the HMAC does not match (compared with hmac.compare_digest); bytes after the 36th are ignored; retired keys still verify. active_versions() -> sorted active versions; all_versions() -> sorted registered versions. Example: k = KeyRing(); k.add_key(1, b'a'); s1 = k.sign(b'm'); k.rotate(2, b'b'); k.verify(b'm', s1) is True; k.retire(1); k.verify(b'm', s1) is still True; k.sign(b'm')[:4] == b'\x00\x00\x00\x02'.

## Reference solution (src/solution.py)

```python
import hashlib
import hmac
import struct


class KeyRing:
    """Versioned HMAC keys with rotation and retirement."""

    def __init__(self) -> None:
        self._keys: dict = {}      # version -> secret
        self._retired: set = set()

    def add_key(self, version: int, secret: bytes) -> None:
        if isinstance(version, bool) or not isinstance(version, int) or not 1 <= version <= 0xFFFFFFFF:
            raise ValueError("version must be an int from 1 to 2**32 - 1")
        if version in self._keys:
            raise ValueError(f"version {version} already registered")
        if not isinstance(secret, (bytes, bytearray)):
            raise TypeError("secret must be bytes")
        if not secret:
            raise ValueError("secret must not be empty")
        self._keys[version] = bytes(secret)

    def rotate(self, version: int, secret: bytes) -> None:
        self.add_key(version, secret)

    def retire(self, version: int) -> None:
        if version not in self._keys:
            raise KeyError(version)
        self._retired.add(version)

    def active_versions(self) -> list:
        return sorted(v for v in self._keys if v not in self._retired)

    def all_versions(self) -> list:
        return sorted(self._keys)

    def current(self) -> int:
        active = self.active_versions()
        if not active:
            raise RuntimeError("no active key")
        return active[-1]

    def _mac(self, version: int, message: bytes) -> bytes:
        return hmac.new(self._keys[version], message, hashlib.sha256).digest()

    def sign(self, message: bytes) -> bytes:
        if not isinstance(message, (bytes, bytearray)):
            raise TypeError("message must be bytes")
        version = self.current()
        return struct.pack(">I", version) + self._mac(version, bytes(message))

    def verify(self, message: bytes, signature: bytes) -> bool:
        if not isinstance(message, (bytes, bytearray)) or not isinstance(signature, (bytes, bytearray)):
            raise TypeError("message and signature must be bytes")
        signature = bytes(signature)
        if len(signature) < 36:
            return False
        version = struct.unpack(">I", signature[:4])[0]
        if version not in self._keys:
            return False
        return hmac.compare_digest(self._mac(version, bytes(message)), signature[4:36])
```

## Full test suite (tests/test_solution.py)

```python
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


def test_signature_layout():
    k = KeyRing()
    k.add_key(7, b"secret")
    sig = k.sign(b"hello")
    assert sig == b"\x00\x00\x00\x07" + hmac.new(b"secret", b"hello", hashlib.sha256).digest()
    assert len(sig) == 36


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


def test_current_is_highest_active_not_highest_registered():
    k = KeyRing()
    k.add_key(1, b"a")
    k.add_key(3, b"c")
    k.add_key(2, b"b")
    assert k.current() == 3
    k.retire(3)
    assert k.current() == 2
    assert k.active_versions() == [1, 2] and k.all_versions() == [1, 2, 3]


def test_no_active_key_raises_runtime_error():
    k = KeyRing()
    with pytest.raises(RuntimeError):
        k.current()
    k.add_key(1, b"a")
    k.retire(1)
    with pytest.raises(RuntimeError):
        k.sign(b"m")


def test_retire_unknown_and_twice():
    k = KeyRing()
    with pytest.raises(KeyError):
        k.retire(9)
    k.add_key(1, b"a")
    k.retire(1)
    k.retire(1)
    assert k.active_versions() == []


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


def test_type_errors_on_sign_and_verify():
    k = KeyRing()
    k.add_key(1, b"a")
    with pytest.raises(TypeError):
        k.sign("text")
    with pytest.raises(TypeError):
        k.verify("m", b"x" * 36)
    with pytest.raises(TypeError):
        k.verify(b"m", "x" * 36)


def test_extra_bytes_after_signature_are_ignored():
    k = KeyRing()
    k.add_key(1, b"a")
    assert k.verify(b"m", k.sign(b"m") + b"trailing") is True


def test_rotation_keeps_old_signatures_valid_and_new_signatures_use_new_key():
    k = KeyRing()
    k.add_key(1, b"a")
    old = k.sign(b"m")
    k.rotate(2, b"b")
    new = k.sign(b"m")
    assert old != new and k.verify(b"m", old) and k.verify(b"m", new)
    assert new[4:] == hmac.new(b"b", b"m", hashlib.sha256).digest()


def test_bytearray_inputs_accepted():
    k = KeyRing()
    k.add_key(1, bytearray(b"a"))
    sig = k.sign(bytearray(b"m"))
    assert k.verify(bytearray(b"m"), bytearray(sig)) is True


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
```
