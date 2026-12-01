# task366: Time-Limited Access Grant

## Description

Implement classes InvalidGrant(ValueError), ExpiredGrant(ValueError), InsufficientScope(ValueError), and GrantStore(secret: bytes) (bytes or bytearray, stored as bytes; TypeError for any other type, ValueError for an empty one). issue(subject: str, scope: list[str], expires_at: int, rng=None) -> str builds the payload {'sub': subject, 'scope': scope, 'exp': expires_at, 'jti': 16 random bytes from rng(16) as hex} where rng defaults to secrets.token_bytes, encodes json.dumps(payload, sort_keys=True) as base64url without padding, and returns that text plus '.' plus base64url of hmac-sha256(secret, encoded payload bytes) without padding; subject must be a non-empty str and scope a list of non-empty str (ValueError otherwise); expires_at must be an int (bool excluded, TypeError). check(grant: str, scope_needed: str, now: int) -> dict verifies in this order: the grant has exactly two parts made only of base64url characters (checked on the whole part, so a non-ASCII character or a trailing newline is invalid) that decode as base64url, the signature matches (hmac.compare_digest), and the payload is a JSON object with exactly the four keys where sub and jti are str, exp is an int (bool excluded), and scope is a list of str, otherwise InvalidGrant; a revoked jti raises InvalidGrant; exp <= now raises ExpiredGrant; scope_needed not in scope raises InsufficientScope; it returns the payload dict. revoke(jti: str) -> None records the id; revoked() -> sorted list of revoked ids. Example: g = store.issue('alice', ['read'], 200, rng=lambda n: b'\x01' * n); store.check(g, 'read', 199)['sub'] == 'alice'; store.check(g, 'read', 200) raises ExpiredGrant; store.check(g, 'write', 100) raises InsufficientScope; after store.revoke('01' * 16), store.check(g, 'read', 100) raises InvalidGrant.

## Reference solution (src/solution.py)

```python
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
```

## Full test suite (tests/test_solution.py)

```python
import base64
import hashlib
import hmac
import json

import pytest

from src.solution import ExpiredGrant, GrantStore, InsufficientScope, InvalidGrant


def fixed(n):
    return b"\x01" * n


def test_worked_example():
    store = GrantStore(b"k")
    g = store.issue("alice", ["read"], 200, rng=fixed)
    assert store.check(g, "read", 199)["sub"] == "alice"
    with pytest.raises(ExpiredGrant):
        store.check(g, "read", 200)
    with pytest.raises(InsufficientScope):
        store.check(g, "write", 100)
    store.revoke("01" * 16)
    with pytest.raises(InvalidGrant):
        store.check(g, "read", 100)


def test_grant_layout_matches_specification():
    store = GrantStore(b"secret")
    g = store.issue("bob", ["a", "b"], 5, rng=fixed)
    encoded, signature = g.split(".")
    payload = json.dumps({"exp": 5, "jti": "01" * 16, "scope": ["a", "b"], "sub": "bob"}, sort_keys=True).encode()
    assert encoded == base64.urlsafe_b64encode(payload).decode().rstrip("=")
    expected = hmac.new(b"secret", encoded.encode(), hashlib.sha256).digest()
    assert signature == base64.urlsafe_b64encode(expected).decode().rstrip("=")


def test_constructor_and_issue_validation():
    with pytest.raises(TypeError):
        GrantStore("k")
    with pytest.raises(ValueError):
        GrantStore(b"")
    store = GrantStore(b"k")
    with pytest.raises(ValueError):
        store.issue("", ["read"], 1)
    with pytest.raises(ValueError):
        store.issue("a", ["read", ""], 1)
    with pytest.raises(ValueError):
        store.issue("a", "read", 1)
    with pytest.raises(TypeError):
        store.issue("a", ["read"], True)


def test_tampered_signature_and_payload_are_invalid():
    store = GrantStore(b"k")
    g = store.issue("alice", ["read"], 200, rng=fixed)
    encoded, signature = g.split(".")
    with pytest.raises(InvalidGrant):
        store.check(encoded + "." + signature[:-1] + ("A" if signature[-1] != "A" else "B"), "read", 0)
    other = GrantStore(b"other").issue("alice", ["read"], 200, rng=fixed)
    with pytest.raises(InvalidGrant):
        store.check(other, "read", 0)


def test_malformed_grants_raise_invalid_grant():
    store = GrantStore(b"k")
    for bad in ("nodot", "a.b.c", "!!!.sig", 123):
        with pytest.raises(InvalidGrant):
            store.check(bad, "read", 0)


def test_check_order_expiry_before_scope_and_revocation_before_expiry():
    store = GrantStore(b"k")
    g = store.issue("alice", ["read"], 10, rng=fixed)
    with pytest.raises(ExpiredGrant):
        store.check(g, "write", 10)
    store.revoke("01" * 16)
    with pytest.raises(InvalidGrant):
        store.check(g, "write", 10)


def test_revoked_list_and_revoking_unknown_ids():
    store = GrantStore(b"k")
    store.revoke("zz")
    store.revoke("aa")
    store.revoke("zz")
    assert store.revoked() == ["aa", "zz"]


def test_payload_with_wrong_keys_is_invalid():
    store = GrantStore(b"k")
    encoded = base64.urlsafe_b64encode(json.dumps({"sub": "a"}).encode()).decode().rstrip("=")
    signature = base64.urlsafe_b64encode(hmac.new(b"k", encoded.encode(), hashlib.sha256).digest()).decode().rstrip("=")
    with pytest.raises(InvalidGrant):
        store.check(encoded + "." + signature, "read", 0)


def test_returned_payload_contents_and_scope_membership():
    store = GrantStore(b"k")
    g = store.issue("carol", ["read", "write"], 50, rng=fixed)
    payload = store.check(g, "write", 49)
    assert payload == {"sub": "carol", "scope": ["read", "write"], "exp": 50, "jti": "01" * 16}


def test_default_rng_gives_distinct_ids():
    store = GrantStore(b"k")
    a = store.check(store.issue("x", ["r"], 9, ), "r", 0)["jti"]
    b = store.check(store.issue("x", ["r"], 9, ), "r", 0)["jti"]
    assert a != b and len(a) == 32


def test_exception_hierarchy():
    assert issubclass(InvalidGrant, ValueError)
    assert issubclass(ExpiredGrant, ValueError)
    assert issubclass(InsufficientScope, ValueError)


def test_grants_of_every_length_round_trip():
    store = GrantStore(b"k")
    for n in range(1, 41):
        subject = "s" * n
        grant = store.issue(subject, ["read"], 500, rng=fixed)
        assert store.check(grant, "read", 100)["sub"] == subject


def test_non_ascii_parts_and_wrong_field_types_raise_invalid_grant():
    store = GrantStore(b"k")
    g = store.issue("alice", ["read"], 500, rng=fixed)
    encoded, signature = g.split(".")
    for bad in (encoded + "\u00e9." + signature, encoded + "." + signature + "\u00e9", g + "\n"):
        with pytest.raises(InvalidGrant):
            store.check(bad, "read", 100)
    for payload in ({"sub": "a", "scope": ["read"], "exp": "x", "jti": "1"},
                    {"sub": "a", "scope": ["read"], "exp": 500, "jti": []},
                    {"sub": "a", "scope": "read", "exp": 500, "jti": "1"},
                    {"sub": 3, "scope": ["read"], "exp": 500, "jti": "1"},
                    {"sub": "a", "scope": ["read"], "exp": True, "jti": "1"}):
        body = base64.urlsafe_b64encode(json.dumps(payload, sort_keys=True).encode()).decode().rstrip("=")
        sig = base64.urlsafe_b64encode(hmac.new(b"k", body.encode("ascii"), hashlib.sha256).digest()).decode().rstrip("=")
        with pytest.raises(InvalidGrant):
            store.check(body + "." + sig, "read", 100)
```
