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


def test_ttl_must_be_positive():
    with pytest.raises(ValueError):
        SessionStore(0)
    with pytest.raises(ValueError):
        SessionStore(-5)


def test_expired_session_is_removed_on_access():
    s = SessionStore(5, token_bytes=counter_bytes())
    tok = s.create("u", 0.0)
    assert s.get_user(tok, 5.0) is None
    assert s._sessions == {}


def test_rotate_invalidates_old_token_and_extends_expiry():
    s = SessionStore(10, token_bytes=counter_bytes())
    old = s.create("u", 0.0)
    new = s.rotate(old, 8.0)
    assert new != old
    assert s.get_user(old, 8.0) is None
    assert s.get_user(new, 17.9) == "u"
    assert s.get_user(new, 18.0) is None


def test_revoke_all_counts_only_that_user():
    s = SessionStore(10, token_bytes=counter_bytes())
    a1 = s.create("a", 0.0)
    a2 = s.create("a", 0.0)
    b1 = s.create("b", 0.0)
    assert s.revoke_all("a") == 2
    assert s.revoke_all("a") == 0
    assert s.get_user(a1, 1.0) is None and s.get_user(a2, 1.0) is None
    assert s.get_user(b1, 1.0) == "b"


def test_unknown_token_returns_none():
    s = SessionStore(10)
    assert s.get_user("AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA", 0.0) is None


def test_small_positive_ttl_is_accepted():
    s = SessionStore(1, token_bytes=counter_bytes())
    tok = s.create("u", 0.0)
    assert s.get_user(tok, 0.9) == "u"
    assert s.get_user(tok, 1.0) is None
    assert SessionStore(0.5).active_count(0.0) == 0
