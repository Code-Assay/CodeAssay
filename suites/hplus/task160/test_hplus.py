import pytest

from src.solution import pbkdf2_hash, verify_password


# Published PBKDF2-HMAC-SHA256 test vectors (password="password", salt="salt"),
# the first one is the known vector of the description.
VEC_1 = "120fb6cffcf8b32c43e7225256c4f837a86548c92ccc35480805987cb70be17b"
VEC_2 = "ae4d0c95af6b46d32d0adff928f06dd02a303f8ef3c251dfd6e2d85a95474c43"


def test_rule01_password_is_encoded_as_utf8():
    """Rule 1: derives a key from the UTF-8 encoding of `password`"""
    # Literals computed with hashlib.pbkdf2_hmac on the UTF-8 bytes of the password.
    assert pbkdf2_hash("naïve café", b"sodium", 2, 32) == (
        "f807b4e2a0ab737f861e2064d62a61289659577db00e4adc88182783a6f7a12b"
    )
    assert pbkdf2_hash("пароль", b"NaCl", 3, 20) == (
        "941b9a2a5d9181a75ba6175ec0b8b17a90acdd83"
    )


def test_rule07_verify_infers_dklen_from_expected_hex():
    """Rule 7: (dklen inferred as len(expected_hex)//2)"""
    # A derived key of 16 bytes is the first half of the known vector of 32 bytes.
    assert verify_password("password", b"salt", 1, VEC_1[:32]) is True
    # 40 bytes, computed with hashlib.pbkdf2_hmac.
    assert verify_password(
        "password",
        b"salt",
        2,
        "ae4d0c95af6b46d32d0adff928f06dd02a303f8ef3c251dfd6e2d85a95474c43830651afcb5c862f",
    ) is True


def test_rule08_password_that_is_not_a_str_raises_type_error():
    """Rule 8: raise TypeError if `password` is not a str"""
    for bad in (None, 1234, b"secret"):
        with pytest.raises(TypeError):
            pbkdf2_hash(bad, b"sodium", 2, 16)


def test_rule09_salt_that_is_not_bytes_raises_type_error():
    """Rule 9: if `salt` is not bytes/bytearray"""
    for bad in ([115, 97, 108, 116], 8):
        with pytest.raises(TypeError):
            pbkdf2_hash("password", bad, 1, 32)


def test_rule10_bytearray_salt_is_accepted():
    """Rule 10: bytes/bytearray"""
    assert pbkdf2_hash("password", bytearray(b"salt"), 1, 32) == VEC_1
    assert pbkdf2_hash("password", bytearray(b"salt"), 2, 32) == VEC_2


def test_rule11_iterations_or_dklen_that_is_not_an_int_raises_type_error():
    """Rule 11: or if `iterations` or `dklen` is not an int"""
    for bad in (2.5, "3"):
        with pytest.raises(TypeError):
            pbkdf2_hash("password", b"salt", bad, 32)
    for bad in (16.0, "16"):
        with pytest.raises(TypeError):
            pbkdf2_hash("password", b"salt", 1, bad)


def test_rule12_bool_is_rejected_as_iterations_and_as_dklen():
    """Rule 12: (bool is not an int here)"""
    with pytest.raises(TypeError):
        pbkdf2_hash("password", b"salt", 1, True)
    with pytest.raises(TypeError):
        pbkdf2_hash("correct horse", b"sodium", True, 16)


def test_rule14_expected_hex_with_other_characters_raises_value_error():
    """Rule 14: in verify_password raise ValueError if `expected_hex` is not valid hex"""
    for bad in ("zz", "12g4", VEC_1[:-1] + "x"):
        with pytest.raises(ValueError):
            verify_password("password", b"salt", 1, bad)


def test_rule15_expected_hex_of_odd_length_raises_value_error():
    """Rule 15: of even length"""
    for bad in ("abc", "1", VEC_1[:-1]):
        with pytest.raises(ValueError):
            verify_password("password", b"salt", 1, bad)
