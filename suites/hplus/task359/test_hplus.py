import hashlib

import pytest

from src.solution import hash_password, verify_and_upgrade, verify_password


def test_rule04_key_field_is_pbkdf2_hmac_sha256_of_password_salt_and_iterations():
    """Rule 4: hash_password derives a 32-byte key with hashlib.pbkdf2_hmac('sha256', password UTF-8, salt, iterations)"""
    salt = bytes(range(16))
    stored = hash_password("correct horse", iterations=1200, salt=salt)
    key = bytes.fromhex(stored.split("$")[3])
    assert len(key) == 32
    assert key == hashlib.pbkdf2_hmac("sha256", b"correct horse", salt, 1200)
    other = hash_password("battery staple", iterations=1001, salt=b"\xf0" * 16)
    assert bytes.fromhex(other.split("$")[3]) == hashlib.pbkdf2_hmac("sha256", b"battery staple", b"\xf0" * 16, 1001)


def test_rule05_password_outside_ascii_is_encoded_as_utf8():
    """Rule 5: password UTF-8"""
    salt = b"\x5a" * 16
    for password in ("naïve café", "пароль"):
        stored = hash_password(password, iterations=1000, salt=salt)
        key = bytes.fromhex(stored.split("$")[3])
        assert key == hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 1000)


def test_rule09_without_salt_and_rng_the_salt_is_16_random_bytes():
    """Rule 9: where rng defaults to secrets.token_bytes"""
    first = bytes.fromhex(hash_password("pw", iterations=1000).split("$")[2])
    second = bytes.fromhex(hash_password("pw", iterations=1000).split("$")[2])
    assert len(first) == 16
    assert len(second) == 16
    assert first != second


def test_rule13_memoryview_or_list_salt_raises_type_error():
    """Rule 13: a non-bytes salt [...] raises TypeError"""
    with pytest.raises(TypeError):
        hash_password("pw", iterations=1000, salt=memoryview(bytes(16)))
    with pytest.raises(TypeError):
        hash_password("pw", iterations=1000, salt=[0] * 16)


def test_rule15_stored_string_with_five_two_or_one_field_raises_value_error():
    """Rule 15: exactly four dollar-separated fields [...] ValueError otherwise"""
    good = hash_password("pw", iterations=1000, salt=b"\x15" * 16)
    for bad in (good + "$00", "pbkdf2-sha256$1000", "pbkdf2-sha256"):
        with pytest.raises(ValueError):
            verify_password("pw", bad)


def test_rule16_stored_string_with_another_scheme_raises_value_error():
    """Rule 16: with the known scheme [...] ValueError otherwise"""
    good = hash_password("pw", iterations=1000, salt=b"\x16" * 16)
    rest = good.split("$", 1)[1]
    for scheme in ("pbkdf2-sha512", "pbkdf2-sha1", "bcrypt"):
        with pytest.raises(ValueError):
            verify_password("pw", scheme + "$" + rest)


def test_rule17_stored_string_with_a_count_that_is_no_integer_raises_value_error():
    """Rule 17: an integer iteration count [...] ValueError otherwise"""
    good = hash_password("pw", iterations=1000, salt=b"\x17" * 16)
    scheme, _, salt_hex, key_hex = good.split("$")
    for count in ("ten", "12.5", ""):
        with pytest.raises(ValueError):
            verify_password("pw", "$".join((scheme, count, salt_hex, key_hex)))


def test_rule18_stored_string_with_a_field_that_is_not_hex_raises_value_error():
    """Rule 18: and valid hex; ValueError otherwise"""
    good = hash_password("pw", iterations=1000, salt=b"\x18" * 16)
    scheme, count, salt_hex, key_hex = good.split("$")
    with pytest.raises(ValueError):
        verify_password("pw", "$".join((scheme, count, salt_hex, "xy" + key_hex[2:])))
    with pytest.raises(ValueError):
        verify_password("pw", "$".join((scheme, count, "0g" + salt_hex[2:], key_hex)))


def test_rule20_wrong_password_or_changed_key_does_not_verify():
    """Rule 20: and compares with hmac.compare_digest"""
    stored = hash_password("Tr0ub4dor", iterations=1000, salt=b"\x20" * 16)
    assert verify_password("tr0ub4dor", stored) is False
    assert verify_password("Tr0ub4dor3", stored) is False
    head, key_hex = stored.rsplit("$", 1)
    changed = ("1" if key_hex[0] == "0" else "0") + key_hex[1:]
    assert verify_password("Tr0ub4dor", head + "$" + changed) is False


def test_rule22_wrong_password_gives_false_and_none():
    """Rule 22: verify_and_upgrade returns (False, None) when verification fails"""
    stored = hash_password("open sesame", iterations=1000, salt=b"\x22" * 16)
    assert verify_and_upgrade("close sesame", stored, iterations=3000, rng=lambda n: b"\x33" * n) == (False, None)
    assert verify_and_upgrade("close sesame", stored, iterations=1000, rng=lambda n: b"\x33" * n) == (False, None)


def test_rule23_right_password_and_count_not_lower_than_target_gives_true_and_none():
    """Rule 23: (True, None) when it succeeds and no rehash is needed"""
    stored = hash_password("open sesame", iterations=3000, salt=b"\x23" * 16)
    assert verify_and_upgrade("open sesame", stored, iterations=3000, rng=lambda n: b"\x44" * n) == (True, None)
    assert verify_and_upgrade("open sesame", stored, iterations=1500, rng=lambda n: b"\x44" * n) == (True, None)
