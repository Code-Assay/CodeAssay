# task359: Password Hash Upgrade Path

## Description

Implement hash_password(password: str, scheme: str = 'pbkdf2-sha256', iterations: int = 200000, salt: bytes | None = None, rng=None) -> str, verify_password(password: str, stored: str) -> bool, needs_rehash(stored: str, iterations: int = 200000) -> bool, and verify_and_upgrade(password: str, stored: str, iterations: int = 200000, rng=None) -> tuple[bool, str | None]. The only supported scheme is 'pbkdf2-sha256' (ValueError for any other). hash_password derives a 32-byte key with hashlib.pbkdf2_hmac('sha256', password UTF-8, salt, iterations) and returns 'pbkdf2-sha256$' + str(iterations) + '$' + salt hex + '$' + key hex; when salt is None it uses 16 bytes from rng(16), where rng defaults to secrets.token_bytes. An empty password raises ValueError; iterations below 1000 (or bool) raises ValueError; a non-bytes salt (bytearray included) raises TypeError. verify_password parses the stored string (exactly four dollar-separated fields with the known scheme, an integer iteration count, and valid hex; ValueError otherwise), recomputes the key with the stored salt and iterations, and compares with hmac.compare_digest. needs_rehash returns True when the stored iteration count is lower than iterations. verify_and_upgrade returns (False, None) when verification fails, (True, None) when it succeeds and no rehash is needed, and (True, new_stored) with a fresh salt from rng at the target iterations otherwise. Example: h = hash_password('pw', iterations=100000, salt=bytes(16)); verify_password('pw', h) is True; needs_rehash(h) is True; verify_and_upgrade('pw', h, rng=lambda n: b'\x01' * n)[1] starts with 'pbkdf2-sha256$200000$' + '01' * 16.

## Reference solution (src/solution.py)

```python
import hashlib
import hmac
import secrets

SCHEME = "pbkdf2-sha256"


def _derive(password: str, salt: bytes, iterations: int) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations, dklen=32)


def hash_password(password: str, scheme: str = SCHEME, iterations: int = 200000, salt=None, rng=None) -> str:
    if scheme != SCHEME:
        raise ValueError(f"unsupported scheme: {scheme!r}")
    if not isinstance(password, str) or not password:
        raise ValueError("password must be a non-empty str")
    if isinstance(iterations, bool) or not isinstance(iterations, int) or iterations < 1000:
        raise ValueError("iterations must be an int >= 1000")
    if salt is None:
        salt = (rng or secrets.token_bytes)(16)
    if not isinstance(salt, bytes):
        raise TypeError("salt must be bytes")
    key = _derive(password, salt, iterations)
    return f"{SCHEME}${iterations}${salt.hex()}${key.hex()}"


def _parse(stored: str) -> tuple:
    if not isinstance(stored, str):
        raise ValueError("stored hash must be a str")
    parts = stored.split("$")
    if len(parts) != 4 or parts[0] != SCHEME or not parts[1].isdigit():
        raise ValueError("malformed stored hash")
    try:
        salt, key = bytes.fromhex(parts[2]), bytes.fromhex(parts[3])
    except ValueError:
        raise ValueError("malformed stored hash") from None
    return int(parts[1]), salt, key


def verify_password(password: str, stored: str) -> bool:
    iterations, salt, key = _parse(stored)
    if not isinstance(password, str):
        raise TypeError("password must be a str")
    return hmac.compare_digest(_derive(password, salt, iterations), key)


def needs_rehash(stored: str, iterations: int = 200000) -> bool:
    return _parse(stored)[0] < iterations


def verify_and_upgrade(password: str, stored: str, iterations: int = 200000, rng=None) -> tuple:
    if not verify_password(password, stored):
        return False, None
    if not needs_rehash(stored, iterations):
        return True, None
    return True, hash_password(password, iterations=iterations, rng=rng)
```

## Full test suite (tests/test_solution.py)

```python
import hashlib

import pytest

from src.solution import hash_password, needs_rehash, verify_and_upgrade, verify_password

ZERO_SALT = bytes(16)


def test_worked_example():
    h = hash_password("pw", iterations=100000, salt=ZERO_SALT)
    assert verify_password("pw", h) is True
    assert needs_rehash(h) is True
    ok, new = verify_and_upgrade("pw", h, rng=lambda n: b"\x01" * n)
    assert ok is True
    assert new.startswith("pbkdf2-sha256$200000$" + "01" * 16 + "$")


def test_stored_format_and_key_value():
    h = hash_password("secret", iterations=1000, salt=b"salt" * 4)
    scheme, iters, salt_hex, key_hex = h.split("$")
    assert (scheme, iters, salt_hex) == ("pbkdf2-sha256", "1000", (b"salt" * 4).hex())
    assert key_hex == hashlib.pbkdf2_hmac("sha256", b"secret", b"salt" * 4, 1000, dklen=32).hex()


def test_invalid_scheme_password_iterations_and_salt():
    with pytest.raises(ValueError):
        hash_password("pw", scheme="md5")
    with pytest.raises(ValueError):
        hash_password("", salt=ZERO_SALT)
    with pytest.raises(ValueError):
        hash_password("pw", iterations=999, salt=ZERO_SALT)
    with pytest.raises(ValueError):
        hash_password("pw", iterations=True, salt=ZERO_SALT)
    with pytest.raises(TypeError):
        hash_password("pw", salt="notbytes")


def test_wrong_password_fails_and_no_upgrade():
    h = hash_password("right", iterations=1000, salt=ZERO_SALT)
    assert verify_password("wrong", h) is False
    assert verify_and_upgrade("wrong", h, iterations=2000) == (False, None)


def test_random_salt_from_rng_and_default_length():
    calls = []

    def rng(n):
        calls.append(n)
        return b"\x07" * n

    h = hash_password("pw", rng=rng)
    assert calls == [16]
    assert h.split("$")[2] == "07" * 16


def test_malformed_stored_hashes_raise_value_error():
    for bad in ("pbkdf2-sha256$1000$00", "sha1$1000$00$00", "pbkdf2-sha256$x$00$00", "pbkdf2-sha256$1000$zz$00", 42):
        with pytest.raises(ValueError):
            verify_password("pw", bad)


def test_needs_rehash_boundary():
    h = hash_password("pw", iterations=150000, salt=ZERO_SALT)
    assert needs_rehash(h, 150000) is False
    assert needs_rehash(h, 150001) is True
    assert needs_rehash(h, 1000) is False


def test_upgrade_not_needed_returns_none():
    h = hash_password("pw", iterations=200000, salt=ZERO_SALT)
    assert verify_and_upgrade("pw", h) == (True, None)


def test_upgraded_hash_verifies_and_uses_target_iterations():
    h = hash_password("pw", iterations=1000, salt=ZERO_SALT)
    ok, new = verify_and_upgrade("pw", h, iterations=2000, rng=lambda n: b"\x02" * n)
    assert ok and verify_password("pw", new)
    assert new.split("$")[1] == "2000"
    assert needs_rehash(new, 2000) is False


def test_non_str_password_in_verify_raises_type_error():
    h = hash_password("pw", iterations=1000, salt=ZERO_SALT)
    with pytest.raises(TypeError):
        verify_password(b"pw", h)


def test_different_salts_give_different_hashes():
    a = hash_password("pw", iterations=1000, salt=b"a" * 16)
    b = hash_password("pw", iterations=1000, salt=b"b" * 16)
    assert a != b and verify_password("pw", a) and verify_password("pw", b)


def test_default_iteration_count_is_two_hundred_thousand():
    stored = hash_password("pw", salt=b"\xab" * 16)
    assert stored.split("$")[1] == "200000"
    assert stored.split("$")[2] == "ab" * 16
    assert verify_password("pw", stored) is True
    assert needs_rehash(stored) is False
    assert needs_rehash(stored, 200001) is True


def test_bytearray_salt_raises_type_error():
    with pytest.raises(TypeError):
        hash_password("pw", iterations=1000, salt=bytearray(16))
```
