import base64
import json

import pytest

from src.solution import ExpiredTokenError, InvalidTokenError, jwt_decode, jwt_encode

SECRET = b"secret"
TOKEN = (
    "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9."
    "eyJleHAiOjE3MDAwMDAwMDAsInN1YiI6ImFsaWNlIn0."
    "dhzn-49rkFJN3R1yDiLSDiFoYj-rTHWsXb68eOU7XQU"
)


def b64(obj):
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def test_example_from_description():
    assert jwt_encode({"sub": "alice", "exp": 1700000000}, SECRET) == TOKEN
    assert jwt_decode(TOKEN, SECRET, 1700000000) == {"sub": "alice", "exp": 1700000000}


def test_exp_boundaries():
    assert jwt_decode(TOKEN, SECRET, 1699999999)["sub"] == "alice"
    assert jwt_decode(TOKEN, SECRET, 1700000000)["sub"] == "alice"
    with pytest.raises(ExpiredTokenError):
        jwt_decode(TOKEN, SECRET, 1700000001)
    assert issubclass(ExpiredTokenError, ValueError)


def test_nbf_boundaries():
    token = jwt_encode({"nbf": 500}, SECRET)
    assert jwt_decode(token, SECRET, 500) == {"nbf": 500}
    assert jwt_decode(token, SECRET, 501) == {"nbf": 500}
    with pytest.raises(InvalidTokenError):
        jwt_decode(token, SECRET, 499)


def test_header_and_payload_use_sorted_compact_json():
    token = jwt_encode({"b": 1, "a": [1, 2]}, SECRET)
    head, body, _ = token.split(".")
    assert base64.urlsafe_b64decode(head + "==") == b'{"alg":"HS256","typ":"JWT"}'
    assert base64.urlsafe_b64decode(body + "=") == b'{"a":[1,2],"b":1}'


def test_expiry_checked_only_after_signature():
    head, body, sig = TOKEN.split(".")
    with pytest.raises(InvalidTokenError):
        jwt_decode(head + "." + body + "." + sig[:-2] + "AA", SECRET, 1800000000)


def test_non_bytes_secret_raises_type_error():
    with pytest.raises(TypeError):
        jwt_encode({}, "secret")
    with pytest.raises(TypeError):
        jwt_decode(TOKEN, "secret", 0)


def test_nan_and_infinite_time_claims_are_invalid():
    for value in (float("nan"), float("inf")):
        with pytest.raises(InvalidTokenError):
            jwt_decode(jwt_encode({"exp": value}, b"s"), b"s", 10 ** 12)
