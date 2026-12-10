import hashlib
import hmac

import pytest

from src.solution import sign_webhook, verify_webhook


def test_rule03_signature_is_hmac_sha256_keyed_with_the_secret():
    """Rule 3: HMAC-SHA256 under secret"""
    body, secret = b'{"id": 8}', b"s3cr3t-key"
    expected = hmac.new(secret, b"2024." + body, hashlib.sha256).hexdigest()
    assert sign_webhook(body, secret, 2024) == f"t=2024,v1={expected}"
    assert verify_webhook(f"t=2024,v1={expected}", body, secret, 2024) is True


def test_rule04_timestamp_digits_are_part_of_the_signed_bytes():
    """Rule 4: of the bytes str(timestamp).encode()"""
    secret = b"key-04"
    for ts in (7, 1700000000):
        expected = hmac.new(secret, str(ts).encode() + b".order", hashlib.sha256).hexdigest()
        assert sign_webhook(b"order", secret, ts) == f"t={ts},v1={expected}"


def test_rule05_dot_stands_between_timestamp_and_body():
    """Rule 5: + b'.' + body"""
    secret = b"key-05"
    expected = hmac.new(secret, b"15.9", hashlib.sha256).hexdigest()
    assert sign_webhook(b"9", secret, 15) == f"t=15,v1={expected}"
    expected_empty_body = hmac.new(secret, b"3.", hashlib.sha256).hexdigest()
    assert sign_webhook(b"", secret, 3) == f"t=3,v1={expected_empty_body}"


def test_rule10_whitespace_around_pairs_is_stripped():
    """Rule 10: whitespace around pairs is stripped"""
    body, secret = b"ping", b"key-10"
    t_pair, v1_pair = sign_webhook(body, secret, 500).split(",")
    assert verify_webhook(f"{t_pair}, {v1_pair}", body, secret, 500) is True
    assert verify_webhook(f"  {t_pair} ,{v1_pair}  ", body, secret, 500) is True
    assert verify_webhook(f"{t_pair},\t{v1_pair}", body, secret, 500) is True


def test_rule11_pair_without_equals_sign_is_ignored():
    """Rule 11: a pair without '=' is ignored"""
    body, secret = b"event", b"key-11"
    t_pair, v1_pair = sign_webhook(body, secret, 640).split(",")
    assert verify_webhook(f"{t_pair},nonsense,{v1_pair}", body, secret, 640) is True
    assert verify_webhook(f"{t_pair},v1,{v1_pair}", body, secret, 640) is True


def test_rule12_unknown_keys_are_ignored():
    """Rule 12: unknown keys are ignored"""
    body, secret = b"event", b"key-12"
    t_pair, v1_pair = sign_webhook(body, secret, 81).split(",")
    assert verify_webhook(f"id=evt_7,{t_pair},{v1_pair}", body, secret, 81) is True
    assert verify_webhook(f"{t_pair},v2=abc123,{v1_pair},scheme=hmac", body, secret, 81) is True


def test_rule13_matching_v1_value_need_not_be_the_last():
    """Rule 13: several v1 values may appear"""
    body, secret = b"event", b"key-13"
    t_pair, v1_pair = sign_webhook(body, secret, 2000).split(",")
    assert verify_webhook(f"{t_pair},{v1_pair},v1=00", body, secret, 2000) is True
    assert verify_webhook(f"{t_pair},v1=aa,{v1_pair},v1=bb", body, secret, 2000) is True


def test_rule19_header_from_the_future_beyond_tolerance_is_rejected():
    """Rule 19: abs("""
    body, secret = b"tick", b"key-19"
    h = sign_webhook(body, secret, 5000)
    assert verify_webhook(h, body, secret, 4700) is True
    assert verify_webhook(h, body, secret, 4699) is False
    assert verify_webhook(h, body, secret, 4989, tolerance=10) is False


def test_rule21_non_str_header_raises_type_error():
    """Rule 21: A non-str header [...] raises TypeError"""
    for header in (1000, ["t=1", "v1=a"], b"t=1,v1=a"):
        with pytest.raises(TypeError):
            verify_webhook(header, b"b", b"key-21", 1)


def test_rule22_non_bytes_body_or_secret_raises_type_error_in_verify():
    """Rule 22: or a non-bytes body or secret, raises TypeError"""
    h = sign_webhook(b"data", b"key-22", 90)
    with pytest.raises(TypeError):
        verify_webhook(h, b"data", "key-22", 90)
    with pytest.raises(TypeError):
        verify_webhook(h, None, b"key-22", 90)
    with pytest.raises(TypeError):
        verify_webhook(h, b"data", 22, 90)


def test_rule23_negative_tolerance_raises_value_error():
    """Rule 23: a tolerance that is negative"""
    h = sign_webhook(b"data", b"key-23", 400)
    for tolerance in (-5, -300):
        with pytest.raises(ValueError):
            verify_webhook(h, b"data", b"key-23", 400, tolerance=tolerance)


def test_rule25_tolerance_that_is_not_an_int_raises_value_error():
    """Rule 25: or not an int raises ValueError"""
    h = sign_webhook(b"data", b"key-25", 400)
    for tolerance in (2.5, "300", None):
        with pytest.raises(ValueError):
            verify_webhook(h, b"data", b"key-25", 400, tolerance=tolerance)


def test_rule26_t_value_of_more_than_20_digits_gives_false():
    """Rule 26: A t value longer than 20 digits is treated as malformed and gives False rather than being converted"""
    body, secret = b"data", b"key-26"
    twenty_digits = 10 ** 19
    assert verify_webhook(sign_webhook(body, secret, twenty_digits), body, secret, twenty_digits) is True
    twenty_one_digits = 10 ** 20
    assert verify_webhook(sign_webhook(body, secret, twenty_one_digits), body, secret, twenty_one_digits) is False
    v1_pair = sign_webhook(body, secret, 1000).split(",")[1]
    assert verify_webhook("t=" + "0" * 18 + "1000," + v1_pair, body, secret, 1000) is False
