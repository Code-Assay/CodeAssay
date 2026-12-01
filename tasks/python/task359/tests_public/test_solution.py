import hashlib

import pytest

from src.solution import hash_password, needs_rehash, verify_and_upgrade, verify_password

ZERO_SALT = bytes(16)


def test_stored_format_and_key_value():
    h = hash_password("secret", iterations=1000, salt=b"salt" * 4)
    scheme, iters, salt_hex, key_hex = h.split("$")
    assert (scheme, iters, salt_hex) == ("pbkdf2-sha256", "1000", (b"salt" * 4).hex())
    assert key_hex == hashlib.pbkdf2_hmac("sha256", b"secret", b"salt" * 4, 1000, dklen=32).hex()


def test_wrong_password_fails_and_no_upgrade():
    h = hash_password("right", iterations=1000, salt=ZERO_SALT)
    assert verify_password("wrong", h) is False
    assert verify_and_upgrade("wrong", h, iterations=2000) == (False, None)


def test_malformed_stored_hashes_raise_value_error():
    for bad in ("pbkdf2-sha256$1000$00", "sha1$1000$00$00", "pbkdf2-sha256$x$00$00", "pbkdf2-sha256$1000$zz$00", 42):
        with pytest.raises(ValueError):
            verify_password("pw", bad)


def test_upgrade_not_needed_returns_none():
    h = hash_password("pw", iterations=200000, salt=ZERO_SALT)
    assert verify_and_upgrade("pw", h) == (True, None)


def test_non_str_password_in_verify_raises_type_error():
    h = hash_password("pw", iterations=1000, salt=ZERO_SALT)
    with pytest.raises(TypeError):
        verify_password(b"pw", h)


def test_default_iteration_count_is_two_hundred_thousand():
    stored = hash_password("pw", salt=b"\xab" * 16)
    assert stored.split("$")[1] == "200000"
    assert stored.split("$")[2] == "ab" * 16
    assert verify_password("pw", stored) is True
    assert needs_rehash(stored) is False
    assert needs_rehash(stored, 200001) is True
