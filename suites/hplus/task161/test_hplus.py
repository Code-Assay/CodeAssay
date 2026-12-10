import pytest

from src.solution import totp

SEED = b"12345678901234567890"


def test_rule02_t0_is_subtracted_from_the_timestamp():
    """Rule 2: timestamp - t0"""
    assert totp(SEED, 1059, period=30, digits=8, algorithm="sha1", t0=1000) == "94287082"
    assert totp(SEED, 1111111200, period=30, digits=8, algorithm="sha1", t0=91) == "07081804"


def test_rule06_sha256_is_used_when_named():
    '''Rule 6: the hash named by `algorithm` ([...] "sha256"'''
    seed = b"12345678901234567890123456789012"
    assert totp(seed, 59, period=30, digits=8, algorithm="sha256") == "46119246"
    assert totp(seed, 1111111109, period=30, digits=8, algorithm="sha256") == "68084774"


def test_rule07_sha512_is_used_when_named():
    '''Rule 7: the hash named by `algorithm` ([...] or "sha512")'''
    seed = b"1234567890123456789012345678901234567890123456789012345678901234"
    assert totp(seed, 59, period=30, digits=8, algorithm="sha512") == "90693936"
    assert totp(seed, 1111111109, period=30, digits=8, algorithm="sha512") == "25091201"


def test_rule13_secret_of_another_type_raises_type_error():
    """Rule 13: raise TypeError if `secret` is not bytes"""
    with pytest.raises(TypeError):
        totp([1, 2, 3], 59)
    with pytest.raises(TypeError):
        totp(20, 59)
    with pytest.raises(TypeError):
        totp(None, 59)


def test_rule14_bytearray_secret_is_accepted():
    """Rule 14: /bytearray"""
    secret = bytearray(b"12345678901234567890")
    assert totp(secret, 59, period=30, digits=8, algorithm="sha1") == "94287082"


def test_rule15_timestamp_that_is_not_an_int_raises_type_error():
    """Rule 15: raise TypeError [...] if any of `timestamp` [...] is not an int"""
    with pytest.raises(TypeError):
        totp(SEED, 59.0)
    with pytest.raises(TypeError):
        totp(SEED, "59")


def test_rule16_period_that_is_not_an_int_raises_type_error():
    """Rule 16: raise TypeError [...] if any of [...] `period` [...] is not an int"""
    with pytest.raises(TypeError):
        totp(SEED, 59, period=30.0)
    with pytest.raises(TypeError):
        totp(SEED, 59, period="30")


def test_rule17_digits_that_is_not_an_int_raises_type_error():
    """Rule 17: raise TypeError [...] if any of [...] `digits` [...] is not an int"""
    with pytest.raises(TypeError):
        totp(SEED, 59, digits=6.0)
    with pytest.raises(TypeError):
        totp(SEED, 59, digits="6")


def test_rule18_t0_that_is_not_an_int_raises_type_error():
    """Rule 18: raise TypeError [...] if any of [...] `t0` is not an int"""
    with pytest.raises(TypeError):
        totp(SEED, 59, t0=0.0)
    with pytest.raises(TypeError):
        totp(SEED, 59, t0="0")


def test_rule19_bool_arguments_raise_type_error():
    """Rule 19: bool is not accepted as an int"""
    with pytest.raises(TypeError):
        totp(SEED, 59, period=True)
    with pytest.raises(TypeError):
        totp(SEED, 59, digits=True)
    with pytest.raises(TypeError):
        totp(SEED, 59, t0=False)
    with pytest.raises(TypeError):
        totp(SEED, False)
