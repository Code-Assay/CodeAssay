"""HS256 JSON Web Token encode and decode."""

import base64
import math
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
        if claim in payload and (isinstance(payload[claim], bool) or not isinstance(payload[claim], (int, float))
                                 or not math.isfinite(payload[claim])):
            raise InvalidTokenError(f"{claim} must be a number")
    if "exp" in payload and payload["exp"] < now:
        raise ExpiredTokenError("token expired")
    if "nbf" in payload and payload["nbf"] > now:
        raise InvalidTokenError("token not yet valid")
    return payload
