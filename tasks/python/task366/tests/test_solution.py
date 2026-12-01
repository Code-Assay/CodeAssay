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
