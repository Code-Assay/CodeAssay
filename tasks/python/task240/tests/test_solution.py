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
