import base64
import hashlib
import hmac
import json

import pytest

from src.solution import ExpiredGrant, GrantStore, InsufficientScope, InvalidGrant


def fixed(n):
    return b"\x01" * n


def test_grant_layout_matches_specification():
    store = GrantStore(b"secret")
    g = store.issue("bob", ["a", "b"], 5, rng=fixed)
    encoded, signature = g.split(".")
    payload = json.dumps({"exp": 5, "jti": "01" * 16, "scope": ["a", "b"], "sub": "bob"}, sort_keys=True).encode()
    assert encoded == base64.urlsafe_b64encode(payload).decode().rstrip("=")
    expected = hmac.new(b"secret", encoded.encode(), hashlib.sha256).digest()
    assert signature == base64.urlsafe_b64encode(expected).decode().rstrip("=")


def test_tampered_signature_and_payload_are_invalid():
    store = GrantStore(b"k")
    g = store.issue("alice", ["read"], 200, rng=fixed)
    encoded, signature = g.split(".")
    with pytest.raises(InvalidGrant):
        store.check(encoded + "." + signature[:-1] + ("A" if signature[-1] != "A" else "B"), "read", 0)
    other = GrantStore(b"other").issue("alice", ["read"], 200, rng=fixed)
    with pytest.raises(InvalidGrant):
        store.check(other, "read", 0)


def test_check_order_expiry_before_scope_and_revocation_before_expiry():
    store = GrantStore(b"k")
    g = store.issue("alice", ["read"], 10, rng=fixed)
    with pytest.raises(ExpiredGrant):
        store.check(g, "write", 10)
    store.revoke("01" * 16)
    with pytest.raises(InvalidGrant):
        store.check(g, "write", 10)


def test_payload_with_wrong_keys_is_invalid():
    store = GrantStore(b"k")
    encoded = base64.urlsafe_b64encode(json.dumps({"sub": "a"}).encode()).decode().rstrip("=")
    signature = base64.urlsafe_b64encode(hmac.new(b"k", encoded.encode(), hashlib.sha256).digest()).decode().rstrip("=")
    with pytest.raises(InvalidGrant):
        store.check(encoded + "." + signature, "read", 0)


def test_default_rng_gives_distinct_ids():
    store = GrantStore(b"k")
    a = store.check(store.issue("x", ["r"], 9, ), "r", 0)["jti"]
    b = store.check(store.issue("x", ["r"], 9, ), "r", 0)["jti"]
    assert a != b and len(a) == 32


def test_grants_of_every_length_round_trip():
    store = GrantStore(b"k")
    for n in range(1, 41):
        subject = "s" * n
        grant = store.issue(subject, ["read"], 500, rng=fixed)
        assert store.check(grant, "read", 100)["sub"] == subject
