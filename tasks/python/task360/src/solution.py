import base64
import hashlib
import hmac
import struct


class BadSignature(ValueError):
    """The cookie is malformed or its signature does not match."""


class ExpiredSignature(ValueError):
    """The cookie is older than the allowed age."""


def _b64(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def _unb64(text: str) -> bytes:
    try:
        return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))
    except (ValueError, TypeError):
        raise BadSignature("malformed base64url") from None


def _check(secret, now, max_age) -> None:
    if not isinstance(secret, bytes):
        raise TypeError("secret must be bytes")
    if isinstance(now, bool) or not isinstance(now, int) or not 0 <= now < 2 ** 64:
        raise ValueError("now must be an int between 0 and 2**64 - 1")
    if max_age is not None and (isinstance(max_age, bool) or not isinstance(max_age, int) or max_age < 0):
        raise ValueError("max_age must be a non-negative int")


def _signature(secret: bytes, body: str) -> str:
    return _b64(hmac.new(secret, body.encode("ascii"), hashlib.sha256).digest())


def sign_cookie(value: str, secret: bytes, now: int, max_age=None) -> str:
    _check(secret, now, max_age)
    if not isinstance(value, str):
        raise TypeError("value must be a str")
    body = _b64(value.encode("utf-8")) + "." + _b64(struct.pack(">Q", now))
    return body + "." + _signature(secret, body)


def unsign_cookie(cookie: str, secret: bytes, now: int, max_age=None) -> str:
    _check(secret, now, max_age)
    if not isinstance(cookie, str):
        raise TypeError("cookie must be a str")
    parts = cookie.split(".")
    if len(parts) != 3:
        raise BadSignature("cookie must have three parts")
    body = parts[0] + "." + parts[1]
    value_raw, stamp_raw = _unb64(parts[0]), _unb64(parts[1])
    _unb64(parts[2])
    if len(stamp_raw) != 8:
        raise BadSignature("malformed timestamp")
    if not hmac.compare_digest(_signature(secret, body), parts[2]):
        raise BadSignature("signature mismatch")
    timestamp = struct.unpack(">Q", stamp_raw)[0]
    if max_age is not None and now - timestamp > max_age:
        raise ExpiredSignature("cookie expired")
    return value_raw.decode("utf-8")
