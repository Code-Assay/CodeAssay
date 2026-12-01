# task240: Session Token Store with Rotation

## Description

Implement class SessionStore(ttl_seconds: float, token_bytes=None) where token_bytes(n: int) -> bytes defaults to secrets.token_bytes; ttl_seconds must be a finite int or float greater than 0 (bool, NaN, and infinity are rejected) else ValueError. All times are floats passed explicitly; the store never reads a clock. create(user_id, now: float) -> str draws 24 random bytes with token_bytes(24) and returns the token base64.urlsafe_b64encode(raw).decode() with trailing '=' removed (32 characters). The store keeps only hashlib.sha256(token.encode()).hexdigest() as the key of its internal dict self._sessions, mapping to a dict with keys user_id and expires_at = now + ttl_seconds; the plain token is never stored. A session is expired when now >= expires_at. get_user(token, now) -> user_id, or None when the token is unknown or expired; an expired session found this way is removed. rotate(token, now) -> str creates a new token for the same user_id with expires_at = now + ttl_seconds, removes the old session immediately, and raises KeyError when token is unknown or expired. revoke(token) -> bool removes the session and returns whether it existed. revoke_all(user_id) -> int removes every session of that user and returns the count. active_count(now) -> int removes every expired session and returns the number remaining. Example: with ttl 10 and token_bytes returning b'\x00' * 24, s.create('u1', 100.0) returns 'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'; s.get_user(that token, 109.9) returns 'u1'; s.get_user(that token, 110.0) returns None.

## Reference solution (src/solution.py)

```python
import base64
import hashlib
import math
import secrets


class SessionStore:
    """Expiring session tokens stored only as SHA-256 digests."""

    def __init__(self, ttl_seconds: float, token_bytes=None) -> None:
        if (isinstance(ttl_seconds, bool) or not isinstance(ttl_seconds, (int, float))
                or not math.isfinite(ttl_seconds) or ttl_seconds <= 0):
            raise ValueError("ttl_seconds must be a positive number")
        self._ttl = float(ttl_seconds)
        self._token_bytes = token_bytes or secrets.token_bytes
        self._sessions: dict[str, dict] = {}

    @staticmethod
    def _key(token: str) -> str:
        return hashlib.sha256(token.encode()).hexdigest()

    def _new_token(self) -> str:
        raw = self._token_bytes(24)
        return base64.urlsafe_b64encode(raw).decode().rstrip("=")

    def _live(self, token: str, now: float) -> dict | None:
        key = self._key(token)
        entry = self._sessions.get(key)
        if entry is None:
            return None
        if now >= entry["expires_at"]:
            del self._sessions[key]
            return None
        return entry

    def create(self, user_id, now: float) -> str:
        token = self._new_token()
        self._sessions[self._key(token)] = {"user_id": user_id, "expires_at": now + self._ttl}
        return token

    def get_user(self, token: str, now: float):
        entry = self._live(token, now)
        return None if entry is None else entry["user_id"]

    def rotate(self, token: str, now: float) -> str:
        entry = self._live(token, now)
        if entry is None:
            raise KeyError("unknown or expired token")
        del self._sessions[self._key(token)]
        return self.create(entry["user_id"], now)

    def revoke(self, token: str) -> bool:
        return self._sessions.pop(self._key(token), None) is not None

    def revoke_all(self, user_id) -> int:
        doomed = [k for k, e in self._sessions.items() if e["user_id"] == user_id]
        for k in doomed:
            del self._sessions[k]
        return len(doomed)

    def active_count(self, now: float) -> int:
        expired = [k for k, e in self._sessions.items() if now >= e["expires_at"]]
        for k in expired:
            del self._sessions[k]
        return len(self._sessions)
```

## Full test suite (tests/test_solution.py)

```python
import hashlib
import itertools

import pytest

from src.solution import SessionStore


def counter_bytes():
    """Deterministic token_bytes: 24 copies of an increasing byte value."""
    counter = itertools.count()

    def token_bytes(n):
        return bytes([next(counter) % 256]) * n

    return token_bytes


def test_worked_example_from_description():
    s = SessionStore(10, token_bytes=lambda n: b"\x00" * n)
    tok = s.create("u1", 100.0)
    assert tok == "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    assert s.get_user(tok, 109.9) == "u1"
    assert s.get_user(tok, 110.0) is None


def test_token_is_32_urlsafe_characters_with_default_rng():
    s = SessionStore(60)
    tok = s.create("u", 0.0)
    assert len(tok) == 32
    assert "=" not in tok and "+" not in tok and "/" not in tok


def test_ttl_must_be_positive():
    with pytest.raises(ValueError):
        SessionStore(0)
    with pytest.raises(ValueError):
        SessionStore(-5)


def test_plain_token_never_stored_only_sha256_key():
    s = SessionStore(60, token_bytes=counter_bytes())
    tok = s.create("u", 0.0)
    keys = list(s._sessions)
    assert keys == [hashlib.sha256(tok.encode()).hexdigest()]
    assert tok not in keys


def test_expired_session_is_removed_on_access():
    s = SessionStore(5, token_bytes=counter_bytes())
    tok = s.create("u", 0.0)
    assert s.get_user(tok, 5.0) is None
    assert s._sessions == {}


def test_rotate_unknown_or_expired_raises_key_error():
    s = SessionStore(5, token_bytes=counter_bytes())
    with pytest.raises(KeyError):
        s.rotate("nope", 0.0)
    tok = s.create("u", 0.0)
    with pytest.raises(KeyError):
        s.rotate(tok, 5.0)


def test_rotate_invalidates_old_token_and_extends_expiry():
    s = SessionStore(10, token_bytes=counter_bytes())
    old = s.create("u", 0.0)
    new = s.rotate(old, 8.0)
    assert new != old
    assert s.get_user(old, 8.0) is None
    assert s.get_user(new, 17.9) == "u"
    assert s.get_user(new, 18.0) is None


def test_revoke_returns_whether_session_existed():
    s = SessionStore(10, token_bytes=counter_bytes())
    tok = s.create("u", 0.0)
    assert s.revoke(tok) is True
    assert s.revoke(tok) is False
    assert s.get_user(tok, 0.0) is None


def test_revoke_all_counts_only_that_user():
    s = SessionStore(10, token_bytes=counter_bytes())
    a1 = s.create("a", 0.0)
    a2 = s.create("a", 0.0)
    b1 = s.create("b", 0.0)
    assert s.revoke_all("a") == 2
    assert s.revoke_all("a") == 0
    assert s.get_user(a1, 1.0) is None and s.get_user(a2, 1.0) is None
    assert s.get_user(b1, 1.0) == "b"


def test_active_count_purges_expired():
    s = SessionStore(10, token_bytes=counter_bytes())
    s.create("a", 0.0)
    s.create("b", 5.0)
    assert s.active_count(9.9) == 2
    assert s.active_count(10.0) == 1
    assert len(s._sessions) == 1


def test_unknown_token_returns_none():
    s = SessionStore(10)
    assert s.get_user("AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA", 0.0) is None


def test_bool_ttl_rejected():
    with pytest.raises(ValueError):
        SessionStore(True)


def test_small_positive_ttl_is_accepted():
    s = SessionStore(1, token_bytes=counter_bytes())
    tok = s.create("u", 0.0)
    assert s.get_user(tok, 0.9) == "u"
    assert s.get_user(tok, 1.0) is None
    assert SessionStore(0.5).active_count(0.0) == 0


def test_nan_and_infinite_ttl_are_rejected():
    for bad in (float("nan"), float("inf"), -float("inf")):
        with pytest.raises(ValueError):
            SessionStore(bad)
```
