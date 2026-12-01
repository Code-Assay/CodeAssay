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


def test_round_trip_without_claims():
    token = jwt_encode({"role": "admin", "id": 7}, b"k")
    assert token.count(".") == 2
    assert "=" not in token
    assert jwt_decode(token, b"k", 0) == {"role": "admin", "id": 7}


def test_exp_boundaries():
    assert jwt_decode(TOKEN, SECRET, 1699999999)["sub"] == "alice"
    assert jwt_decode(TOKEN, SECRET, 1700000000)["sub"] == "alice"
    with pytest.raises(ExpiredTokenError):
        jwt_decode(TOKEN, SECRET, 1700000001)
    assert issubclass(ExpiredTokenError, ValueError)


def test_alg_none_and_other_algs_rejected():
    payload = b64({"sub": "alice"})
    for header in ({"alg": "none", "typ": "JWT"}, {"alg": "hs256"}, {"alg": "HS512"}, {"typ": "JWT"}):
        h = b64(header)
        sig = jwt_encode({}, SECRET).split(".")[2]
        with pytest.raises(InvalidTokenError):
            jwt_decode(h + "." + payload + "." + sig, SECRET, 0)
        with pytest.raises(InvalidTokenError):
            jwt_decode(h + "." + payload + ".", SECRET, 0)
    assert issubclass(InvalidTokenError, ValueError)


def test_nbf_boundaries():
    token = jwt_encode({"nbf": 500}, SECRET)
    assert jwt_decode(token, SECRET, 500) == {"nbf": 500}
    assert jwt_decode(token, SECRET, 501) == {"nbf": 500}
    with pytest.raises(InvalidTokenError):
        jwt_decode(token, SECRET, 499)


def test_tampered_signature_payload_or_secret_rejected():
    head, body, sig = TOKEN.split(".")
    bad_sig = sig[:-1] + ("A" if sig[-1] != "A" else "B")
    with pytest.raises(InvalidTokenError):
        jwt_decode(head + "." + body + "." + bad_sig, SECRET, 0)
    with pytest.raises(InvalidTokenError):
        jwt_decode(head + "." + b64({"sub": "bob", "exp": 1700000000}) + "." + sig, SECRET, 0)
    with pytest.raises(InvalidTokenError):
        jwt_decode(TOKEN, b"Secret", 0)


def test_header_and_payload_use_sorted_compact_json():
    token = jwt_encode({"b": 1, "a": [1, 2]}, SECRET)
    head, body, _ = token.split(".")
    assert base64.urlsafe_b64decode(head + "==") == b'{"alg":"HS256","typ":"JWT"}'
    assert base64.urlsafe_b64decode(body + "=") == b'{"a":[1,2],"b":1}'


def test_wrong_part_count_rejected():
    head, body, sig = TOKEN.split(".")
    for bad in (head + "." + body, TOKEN + ".x", "", "abc"):
        with pytest.raises(InvalidTokenError):
            jwt_decode(bad, SECRET, 0)


def test_expiry_checked_only_after_signature():
    head, body, sig = TOKEN.split(".")
    with pytest.raises(InvalidTokenError):
        jwt_decode(head + "." + body + "." + sig[:-2] + "AA", SECRET, 1800000000)


def test_malformed_base64_or_json_rejected():
    head, body, sig = TOKEN.split(".")
    with pytest.raises(InvalidTokenError):
        jwt_decode("e#yJ." + body + "." + sig, SECRET, 0)
    not_json = base64.urlsafe_b64encode(b"{not json").decode().rstrip("=")
    signing = head + "." + not_json
    import hashlib
    import hmac
    good = base64.urlsafe_b64encode(
        hmac.new(SECRET, signing.encode(), hashlib.sha256).digest()
    ).decode().rstrip("=")
    with pytest.raises(InvalidTokenError):
        jwt_decode(signing + "." + good, SECRET, 0)
    arr = base64.urlsafe_b64encode(b"[1,2]").decode().rstrip("=")
    signing = head + "." + arr
    good = base64.urlsafe_b64encode(
        hmac.new(SECRET, signing.encode(), hashlib.sha256).digest()
    ).decode().rstrip("=")
    with pytest.raises(InvalidTokenError):
        jwt_decode(signing + "." + good, SECRET, 0)


def test_non_bytes_secret_raises_type_error():
    with pytest.raises(TypeError):
        jwt_encode({}, "secret")
    with pytest.raises(TypeError):
        jwt_decode(TOKEN, "secret", 0)


def test_non_ascii_parts_trailing_newline_and_non_numeric_claims_are_invalid():
    token = jwt_encode({"sub": "a"}, b"s")
    h, p, s = token.split(".")
    with pytest.raises(InvalidTokenError):
        jwt_decode(h + "." + p + "\u00e9." + s, b"s", 0)
    with pytest.raises(InvalidTokenError):
        jwt_decode(h + "." + p + "." + s + "\u00e9", b"s", 0)
    with pytest.raises(InvalidTokenError):
        jwt_decode(token + "\n", b"s", 0)
    with pytest.raises(InvalidTokenError):
        jwt_decode(jwt_encode({"exp": "soon"}, b"s"), b"s", 0)
    with pytest.raises(InvalidTokenError):
        jwt_decode(jwt_encode({"nbf": True}, b"s"), b"s", 0)
    assert jwt_decode(jwt_encode({"exp": 10.5}, b"s"), b"s", 10) == {"exp": 10.5}


def test_nan_and_infinite_time_claims_are_invalid():
    for value in (float("nan"), float("inf")):
        with pytest.raises(InvalidTokenError):
            jwt_decode(jwt_encode({"exp": value}, b"s"), b"s", 10 ** 12)
