import base64
import hashlib
import hmac
import json

import pytest

from src.solution import InvalidTokenError, jwt_decode, jwt_encode

KEY = b"hplus-key"
HEAD = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9"


def b64(obj):
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def b64_bytes(raw):
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def signed(head, body, key=KEY):
    """Token whose third part is the HS256 signature over the two given parts as they stand."""
    signing = head + "." + body
    digest = hmac.new(key, signing.encode("ascii"), hashlib.sha256).digest()
    return signing + "." + b64_bytes(digest)


def test_rule01_invalid_token_error_is_a_value_error():
    """Rule 01: Define `class InvalidTokenError(ValueError)`"""
    assert issubclass(InvalidTokenError, ValueError)


def test_rule05_part_with_a_character_outside_the_alphabet_is_invalid():
    '''Rule 05: decoding accepts only the characters A-Z, a-z, 0-9, "-" and "_"'''
    # the payloads {"sub":"a"}, {"id":">>>"} and {"ok":"??>"} with "=" kept, "+" for "-" and "/" for "_"
    for body in ("eyJzdWIiOiJhIn0=", "eyJpZCI6Ij4+PiJ9", "eyJvayI6Ij8/PiJ9"):
        with pytest.raises(InvalidTokenError):
            jwt_decode(signed(HEAD, body), KEY, 0)


def test_rule15_token_without_exactly_three_parts_is_invalid():
    '''Rule 15: the token has exactly three "." separated parts, else InvalidTokenError'''
    token = jwt_encode({"id": 3}, KEY)
    head, body, sig = token.split(".")
    for bad in (token + "." + sig, token + ".", head + "." + sig, body):
        with pytest.raises(InvalidTokenError):
            jwt_decode(bad, KEY, 0)


def test_rule16_header_that_is_not_a_json_object_is_invalid():
    """Rule 16: the header decodes as base64url and JSON to a dict"""
    body = b64({"sub": "a"})
    for header in (["HS256"], "HS256", 256, None):
        with pytest.raises(InvalidTokenError):
            jwt_decode(signed(b64(header), body), KEY, 0)


def test_rule17_other_alg_values_are_invalid_with_a_matching_signature():
    '''Rule 17: whose "alg" is exactly the string "HS256" ([...] or anything else raises InvalidTokenError)'''
    body = b64({"sub": "a"})
    headers = (
        {"alg": "HS384", "typ": "JWT"},
        {"alg": "RS256", "typ": "JWT"},
        {"alg": "HS256 ", "typ": "JWT"},
        {"alg": ["HS256"], "typ": "JWT"},
        {"typ": "JWT", "kid": "1"},
    )
    for header in headers:
        with pytest.raises(InvalidTokenError):
            jwt_decode(signed(b64(header), body), KEY, 0)


def test_rule18_alg_none_is_invalid_with_a_matching_or_an_empty_signature():
    '''Rule 18: an alg of "none" [...] raises InvalidTokenError'''
    head = b64({"alg": "none", "typ": "JWT"})
    body = b64({"sub": "root"})
    with pytest.raises(InvalidTokenError):
        jwt_decode(signed(head, body), KEY, 0)
    with pytest.raises(InvalidTokenError):
        jwt_decode(head + "." + body + ".", KEY, 0)


def test_rule19_lower_case_alg_is_invalid_with_a_matching_signature():
    '''Rule 19: an alg of [...] "hs256" [...] raises InvalidTokenError'''
    body = b64({"sub": "a"})
    for header in ({"alg": "hs256", "typ": "JWT"}, {"alg": "hs256"}):
        with pytest.raises(InvalidTokenError):
            jwt_decode(signed(b64(header), body), KEY, 0)


def test_rule21_payload_that_is_not_a_json_object_is_invalid():
    """Rule 21: the payload decodes as base64url and JSON to a dict, else InvalidTokenError"""
    for payload in ("alice", 17, None, [["sub", "alice"]], True):
        with pytest.raises(InvalidTokenError):
            jwt_decode(signed(HEAD, b64(payload)), KEY, 0)


def test_rule27_part_that_cannot_be_base64url_is_invalid():
    """Rule 27: Any malformed base64url [...] anywhere raises InvalidTokenError"""
    body = b64({"uid": 7})
    with pytest.raises(InvalidTokenError):
        jwt_decode(signed("QQQQQ", body), KEY, 0)
    with pytest.raises(InvalidTokenError):
        jwt_decode(signed(HEAD, body + "Q"), KEY, 0)


def test_rule28_part_that_is_not_json_is_invalid():
    """Rule 28: or JSON anywhere raises InvalidTokenError"""
    body = b64({"sub": "a"})
    with pytest.raises(InvalidTokenError):
        jwt_decode(signed(b64_bytes(b"plain text"), body), KEY, 0)
    for raw in (b'{"sub":', b"{'sub': 'a'}", b'{"sub":"a"} extra'):
        with pytest.raises(InvalidTokenError):
            jwt_decode(signed(HEAD, b64_bytes(raw)), KEY, 0)


def test_rule29_part_with_a_trailing_newline_is_invalid():
    """Rule 29: (checked on the whole part, so a trailing newline [...] is malformed)"""
    body = b64({"uid": 7})
    with pytest.raises(InvalidTokenError):
        jwt_decode(signed(HEAD + "\n", body), KEY, 0)
    with pytest.raises(InvalidTokenError):
        jwt_decode(signed(HEAD, body + "\n"), KEY, 0)


def test_rule30_part_with_a_non_ascii_character_is_invalid():
    """Rule 30: or a non-ASCII character is malformed"""
    head, body, sig = jwt_encode({"uid": 7}, KEY).split(".")
    for bad in (
        head + "." + body[:4] + "а" + body[4:] + "." + sig,
        head + "." + body + "." + sig + "７",
        head + "ü." + body + "." + sig,
    ):
        with pytest.raises(InvalidTokenError):
            jwt_decode(bad, KEY, 0)


def test_rule31_time_claim_that_is_not_a_number_is_invalid():
    """Rule 31: An exp or nbf claim that is present but not a finite int or float [...] raises InvalidTokenError"""
    for payload in ({"exp": "4102444800"}, {"exp": [4102444800]}, {"nbf": {"t": 0}}, {"nbf": "0"}):
        with pytest.raises(InvalidTokenError):
            jwt_decode(jwt_encode(payload, KEY), KEY, 100)


def test_rule32_bool_time_claim_is_invalid():
    """Rule 32: (bool [...] excluded)"""
    with pytest.raises(InvalidTokenError):
        jwt_decode(jwt_encode({"exp": True}, KEY), KEY, 0)
    with pytest.raises(InvalidTokenError):
        jwt_decode(jwt_encode({"nbf": False}, KEY), KEY, 5)


def test_rule35_secret_of_another_type_raises_type_error():
    """Rule 35: `secret` that is not bytes or bytearray raises TypeError in both functions"""
    token = jwt_encode({"uid": 7}, KEY)
    for secret in (16, [1, 2, 3], memoryview(KEY), None):
        with pytest.raises(TypeError):
            jwt_encode({"uid": 7}, secret)
        with pytest.raises(TypeError):
            jwt_decode(token, secret, 0)
