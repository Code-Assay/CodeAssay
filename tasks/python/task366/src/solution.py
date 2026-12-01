import base64
import hashlib
import hmac
import json
import re
import secrets

_B64URL = re.compile(r"[A-Za-z0-9_-]*")


class InvalidGrant(ValueError):
    pass


class ExpiredGrant(ValueError):
    pass


class InsufficientScope(ValueError):
    pass


def _b64(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def _unb64(text: str) -> bytes:
    try:
        return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))
    except (ValueError, TypeError):
        raise InvalidGrant("malformed base64url") from None


class GrantStore:
    def __init__(self, secret: bytes) -> None:
        if not isinstance(secret, (bytes, bytearray)):
            raise TypeError("secret must be bytes")
        if not secret:
            raise ValueError("secret must not be empty")
        self._secret = bytes(secret)
        self._revoked: set = set()

    def _sign(self, encoded: str) -> str:
        return _b64(hmac.new(self._secret, encoded.encode("ascii"), hashlib.sha256).digest())

    def issue(self, subject: str, scope: list, expires_at: int, rng=None) -> str:
        if not isinstance(subject, str) or not subject:
            raise ValueError("subject must be a non-empty str")
        if not isinstance(scope, list) or any(not isinstance(s, str) or not s for s in scope):
            raise ValueError("scope must be a list of non-empty str")
        if isinstance(expires_at, bool) or not isinstance(expires_at, int):
            raise TypeError("expires_at must be an int")
        jti = (rng or secrets.token_bytes)(16).hex()
        payload = {"sub": subject, "scope": list(scope), "exp": expires_at, "jti": jti}
        encoded = _b64(json.dumps(payload, sort_keys=True).encode("utf-8"))
        return encoded + "." + self._sign(encoded)

    def check(self, grant: str, scope_needed: str, now: int) -> dict:
        if not isinstance(grant, str) or grant.count(".") != 1:
            raise InvalidGrant("grant must have two parts")
        encoded, signature = grant.split(".")
        for part in (encoded, signature):
            if not _B64URL.fullmatch(part):
                raise InvalidGrant("malformed base64url")
        _unb64(signature)
        if not hmac.compare_digest(self._sign(encoded), signature):
            raise InvalidGrant("signature mismatch")
        try:
            payload = json.loads(_unb64(encoded).decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            raise InvalidGrant("malformed payload") from None
        if not isinstance(payload, dict) or set(payload) != {"sub", "scope", "exp", "jti"}:
            raise InvalidGrant("payload must hold sub, scope, exp, and jti")
        if (not isinstance(payload["sub"], str) or not isinstance(payload["jti"], str)
                or isinstance(payload["exp"], bool) or not isinstance(payload["exp"], int)
                or not isinstance(payload["scope"], list)
                or any(not isinstance(s, str) for s in payload["scope"])):
            raise InvalidGrant("payload fields have the wrong types")
        if payload["jti"] in self._revoked:
            raise InvalidGrant("grant revoked")
        if payload["exp"] <= now:
            raise ExpiredGrant("grant expired")
        if scope_needed not in payload["scope"]:
            raise InsufficientScope(f"scope {scope_needed!r} not granted")
        return payload

    def revoke(self, jti: str) -> None:
        self._revoked.add(jti)

    def revoked(self) -> list:
        return sorted(self._revoked)
