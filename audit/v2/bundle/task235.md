# task235: JWT HS256 Sign and Verify

## Description

In src/solution.py implement JSON Web Tokens signed with HS256 using only the Python standard library (json, base64, hmac, hashlib). Define `class InvalidTokenError(ValueError)` and `class ExpiredTokenError(ValueError)`. Base64url encoding means base64.urlsafe_b64encode with all trailing "=" removed; decoding accepts only the characters A-Z, a-z, 0-9, "-" and "_" and restores the padding before decoding. JSON is serialized with json.dumps(obj, sort_keys=True, separators=(",", ":")) and encoded as UTF-8. `jwt_encode(payload: dict, secret: bytes) -> str` builds the header {"alg":"HS256","typ":"JWT"}, forms signing_input = base64url(header JSON) + "." + base64url(payload JSON), computes the HMAC-SHA256 of the ASCII bytes of signing_input under `secret`, and returns signing_input + "." + base64url(that 32 byte digest). `jwt_decode(token: str, secret: bytes, now: int) -> dict` checks, in this order: the token has exactly three "." separated parts, else InvalidTokenError; the header decodes as base64url and JSON to a dict whose "alg" is exactly the string "HS256" (an alg of "none", "hs256", or anything else raises InvalidTokenError); the third part equals the base64url signature recomputed over the first two parts, compared with hmac.compare_digest, else InvalidTokenError; the payload decodes as base64url and JSON to a dict, else InvalidTokenError; if the payload has an "exp" claim and exp < now, raises ExpiredTokenError; if it has an "nbf" claim and nbf > now, raises InvalidTokenError. A token with exp equal to now or nbf equal to now is accepted. On success it returns the payload dict. Any malformed base64url or JSON anywhere raises InvalidTokenError; each of the three parts must consist only of base64url characters (checked on the whole part, so a trailing newline or a non-ASCII character is malformed), and this check may happen before the signature check because both raise InvalidTokenError. An exp or nbf claim that is present but not an int or float (bool excluded) raises InvalidTokenError. `secret` that is not bytes or bytearray raises TypeError in both functions. Example: jwt_encode({"sub": "alice", "exp": 1700000000}, b"secret") returns "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJleHAiOjE3MDAwMDAwMDAsInN1YiI6ImFsaWNlIn0.dhzn-49rkFJN3R1yDiLSDiFoYj-rTHWsXb68eOU7XQU", and jwt_decode of that token with b"secret" and now=1700000000 returns {"sub": "alice", "exp": 1700000000}.

## Reference solution (src/solution.py)

```python
"""HS256 JSON Web Token encode and decode."""

import base64
import hashlib
import hmac
import json
import re

_B64URL_RE = re.compile(r"[A-Za-z0-9_-]*")


class InvalidTokenError(ValueError):
    pass


class ExpiredTokenError(ValueError):
    pass


def _b64encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode("ascii").rstrip("=")


def _b64decode(text: str) -> bytes:
    if not _B64URL_RE.fullmatch(text):
        raise InvalidTokenError("invalid base64url")
    try:
        return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))
    except ValueError as exc:
        raise InvalidTokenError("invalid base64url") from exc


def _json_dict(part: str) -> dict:
    try:
        obj = json.loads(_b64decode(part).decode("utf-8"))
    except (ValueError, UnicodeDecodeError) as exc:
        raise InvalidTokenError("invalid JSON") from exc
    if not isinstance(obj, dict):
        raise InvalidTokenError("JSON object required")
    return obj


def _dumps(obj: dict) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _sign(signing_input: str, secret: bytes) -> str:
    digest = hmac.new(bytes(secret), signing_input.encode("ascii"), hashlib.sha256).digest()
    return _b64encode(digest)


def jwt_encode(payload: dict, secret: bytes) -> str:
    if not isinstance(secret, (bytes, bytearray)):
        raise TypeError("secret must be bytes")
    header = {"alg": "HS256", "typ": "JWT"}
    signing_input = _b64encode(_dumps(header)) + "." + _b64encode(_dumps(payload))
    return signing_input + "." + _sign(signing_input, secret)


def jwt_decode(token: str, secret: bytes, now: int) -> dict:
    if not isinstance(secret, (bytes, bytearray)):
        raise TypeError("secret must be bytes")
    parts = token.split(".") if isinstance(token, str) else []
    if len(parts) != 3:
        raise InvalidTokenError("token must have three parts")
    for part in parts:
        if not _B64URL_RE.fullmatch(part):
            raise InvalidTokenError("invalid base64url")
    header = _json_dict(parts[0])
    if header.get("alg") != "HS256":
        raise InvalidTokenError("unsupported alg")
    expected = _sign(parts[0] + "." + parts[1], secret)
    if not hmac.compare_digest(expected, parts[2]):
        raise InvalidTokenError("signature mismatch")
    payload = _json_dict(parts[1])
    for claim in ("exp", "nbf"):
        if claim in payload and (isinstance(payload[claim], bool) or not isinstance(payload[claim], (int, float))):
            raise InvalidTokenError(f"{claim} must be a number")
    if "exp" in payload and payload["exp"] < now:
        raise ExpiredTokenError("token expired")
    if "nbf" in payload and payload["nbf"] > now:
        raise InvalidTokenError("token not yet valid")
    return payload
```

## Full test suite (tests/test_solution.py)

```python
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
```
