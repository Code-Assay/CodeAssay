import hashlib

import pytest

from src.solution import SessionStore


def byte_source(*values):
    """token_bytes for the tests: each call returns n copies of the next byte value."""
    it = iter(values)

    def token_bytes(n):
        return bytes([next(it)]) * n

    return token_bytes


def test_rule01_store_without_token_bytes_draws_its_own_tokens():
    """Rule 1: token_bytes(n: int) -> bytes defaults to secrets.token_bytes"""
    for store in (SessionStore(30), SessionStore(30, token_bytes=None)):
        first = store.create("ann", 1.0)
        second = store.create("bob", 1.0)
        assert first != second
        assert store.get_user(first, 2.0) == "ann"
        assert store.get_user(second, 2.0) == "bob"


def test_rule02_ttl_that_is_not_a_number_raises_value_error():
    """Rule 2: ttl_seconds must be a finite int or float [...] else ValueError"""
    for bad in ("10", None, [10]):
        with pytest.raises(ValueError):
            SessionStore(bad)


def test_rule04_bool_ttl_raises_value_error():
    """Rule 4: bool, [...] are rejected"""
    with pytest.raises(ValueError):
        SessionStore(True)
    with pytest.raises(ValueError):
        SessionStore(True, token_bytes=byte_source(0x07))


def test_rule05_nan_ttl_raises_value_error():
    """Rule 5: NaN, [...] are rejected"""
    with pytest.raises(ValueError):
        SessionStore(float("nan"))


def test_rule06_infinite_ttl_raises_value_error():
    """Rule 6: and infinity are rejected"""
    with pytest.raises(ValueError):
        SessionStore(float("inf"))


def test_rule08_token_uses_the_urlsafe_alphabet():
    """Rule 8: returns the token base64.urlsafe_b64encode(raw).decode()"""
    assert SessionStore(60, token_bytes=byte_source(0xFF)).create("u", 0.0) == "_" * 32
    assert SessionStore(60, token_bytes=byte_source(0xFB)).create("u", 0.0) == "-_v7" * 8


def test_rule10_sessions_are_keyed_by_the_sha256_of_the_token():
    """Rule 10: The store keeps only hashlib.sha256(token.encode()).hexdigest() as the key of its internal dict self._sessions"""
    s = SessionStore(45, token_bytes=byte_source(0x41, 0x9C))
    first = s.create("ann", 3.0)
    second = s.create("bob", 4.0)
    assert set(s._sessions) == {hashlib.sha256(t.encode()).hexdigest() for t in (first, second)}


def test_rule11_stored_value_is_a_dict_with_user_id_and_expires_at():
    """Rule 11: mapping to a dict with keys user_id and expires_at"""
    s = SessionStore(30, token_bytes=byte_source(0x21))
    s.create("carol", 100.0)
    (entry,) = s._sessions.values()
    assert isinstance(entry, dict)
    assert "user_id" in entry
    assert "expires_at" in entry


def test_rule21_rotate_of_an_unknown_token_raises_key_error():
    """Rule 21: raises KeyError when token is unknown"""
    # one value for each call, since a rotate that fails may have drawn its bytes before
    s = SessionStore(20, token_bytes=byte_source(0x33, 0x34, 0x35))
    with pytest.raises(KeyError):
        s.rotate("never-issued-token", 1.0)
    tok = s.create("dave", 1.0)
    with pytest.raises(KeyError):
        s.rotate(tok + "x", 2.0)


def test_rule22_rotate_of_an_expired_token_raises_key_error():
    """Rule 22: raises KeyError when token is [...] or expired"""
    s = SessionStore(30, token_bytes=byte_source(0x44, 0x45))
    tok = s.create("erin", 100.0)
    with pytest.raises(KeyError):
        s.rotate(tok, 131.5)
    short = SessionStore(0.5, token_bytes=byte_source(0x46, 0x47))
    tok = short.create("finn", 2.0)
    with pytest.raises(KeyError):
        short.rotate(tok, 9.0)


def test_rule23_revoke_removes_the_session():
    """Rule 23: revoke(token) -> bool removes the session"""
    s = SessionStore(50, token_bytes=byte_source(0x51, 0x52))
    keep = s.create("fay", 0.0)
    gone = s.create("gus", 0.0)
    s.revoke(gone)
    assert s.get_user(gone, 1.0) is None
    assert s.get_user(keep, 1.0) == "fay"


def test_rule24_revoke_returns_whether_the_session_existed():
    """Rule 24: and returns whether it existed"""
    s = SessionStore(50, token_bytes=byte_source(0x61))
    assert s.revoke("no-such-token") is False
    tok = s.create("hal", 0.0)
    assert s.revoke(tok) is True


def test_rule27_active_count_removes_the_expired_sessions_from_the_store():
    """Rule 27: active_count(now) -> int removes every expired session"""
    s = SessionStore(20, token_bytes=byte_source(0x71, 0x72, 0x73))
    s.create("ida", 0.0)
    s.create("jon", 3.0)
    s.create("kim", 15.0)
    s.active_count(25.0)
    assert len(s._sessions) == 1
    s.active_count(40.0)
    assert len(s._sessions) == 0


def test_rule28_active_count_returns_the_number_of_sessions_that_remain():
    """Rule 28: and returns the number remaining"""
    s = SessionStore(20, token_bytes=byte_source(0x81, 0x82, 0x83))
    s.create("lea", 0.0)
    s.create("max", 3.0)
    s.create("ned", 15.0)
    assert s.active_count(21.0) == 2
    assert s.active_count(30.0) == 1
    assert s.active_count(50.0) == 0
