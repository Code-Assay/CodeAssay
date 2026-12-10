import base64
import hashlib
import hmac
import json

import pytest

from src.solution import ExpiredGrant, GrantStore, InvalidGrant


def _b64(raw):
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def _signed(secret, first_part):
    """A grant with the given first part and a signature made as the description says."""
    return first_part + "." + _b64(hmac.new(secret, first_part.encode("utf-8"), hashlib.sha256).digest())


def _grant(secret, payload):
    """A correctly signed grant for a payload written by hand."""
    return _signed(secret, _b64(json.dumps(payload, sort_keys=True).encode("utf-8")))


def _threes(n):
    return b"\x33" * n


def test_rule02_bytearray_secret_works_like_the_same_bytes():
    """Rule 2: bytes or bytearray, stored as bytes"""
    store = GrantStore(bytearray(b"mellow-key"))
    grant = store.issue("dana", ["list"], 90, rng=_threes)
    assert store.check(grant, "list", 10)["sub"] == "dana"
    # The same key given as bytes builds the same grant from the same arguments.
    assert GrantStore(b"mellow-key").issue("dana", ["list"], 90, rng=_threes) == grant


def test_rule03_secret_of_another_type_raises_type_error():
    """Rule 3: TypeError for any other type"""
    for bad in ("pass phrase", 7, 2.5, [1, 2, 3]):
        with pytest.raises(TypeError):
            GrantStore(bad)


def test_rule07_issue_without_rng_gives_a_new_id_each_time():
    """Rule 7: where rng defaults to secrets.token_bytes"""
    store = GrantStore(b"north")
    ids = [store.check(store.issue("pat", ["view"], 77), "view", 3)["jti"] for _ in range(3)]
    ids.append(store.check(store.issue("pat", ["view"], 77, rng=None), "view", 3)["jti"])
    assert len(set(ids)) == 4


def test_rule08_payload_text_is_json_with_sorted_keys():
    """Rule 8: encodes json.dumps(payload, sort_keys=True)"""
    store = GrantStore(b"harbor")
    for subject, scope, expires_at in (("mallory", ["audit", "export"], 1234), ("zed", ["b", "a"], 7)):
        first = store.issue(subject, scope, expires_at, rng=_threes).split(".")[0]
        text = base64.urlsafe_b64decode(first + "=" * (-len(first) % 4))
        payload = {"sub": subject, "scope": scope, "exp": expires_at, "jti": "33" * 16}
        assert text == json.dumps(payload, sort_keys=True).encode("utf-8")


def test_rule15_expires_at_of_another_type_raises_type_error():
    """Rule 15: expires_at must be an int ([...] TypeError)"""
    store = GrantStore(b"harbor")
    for bad in ("300", 300.0, None, [300]):
        with pytest.raises(TypeError):
            store.issue("pat", ["view"], bad)


def test_rule17_checks_run_in_the_stated_order():
    """Rule 17: verifies in this order"""
    store = GrantStore(b"harbor")
    grant = store.issue("pat", ["view"], 40, rng=_threes)
    # expired and without the needed scope: the expiry comes first
    with pytest.raises(ExpiredGrant):
        store.check(grant, "edit", 41)
    # wrong signature, expired and without the needed scope: the signature comes first
    first, signature = grant.split(".")
    with pytest.raises(InvalidGrant):
        store.check(first + "." + signature[::-1], "edit", 41)
    # revoked and expired: the revocation comes first
    store.revoke("33" * 16)
    with pytest.raises(InvalidGrant):
        store.check(grant, "view", 41)
    with pytest.raises(InvalidGrant):
        store.check(grant, "edit", 41)


def test_rule19_part_with_a_character_outside_base64url_is_invalid():
    """Rule 19: made only of base64url characters [...] otherwise InvalidGrant"""
    secret = b"harbor"
    store = GrantStore(secret)
    for subject in ("u", "uv", "uvw"):
        first = store.issue(subject, ["view"], 900, rng=_threes).split(".")[0]
        for bad in (first + "!", "*" + first, first + " ", first + "!!!!"):
            with pytest.raises(InvalidGrant):
                store.check(_signed(secret, bad), "view", 100)


def test_rule21_first_part_with_a_trailing_newline_is_invalid():
    """Rule 21: or a trailing newline is invalid [...] otherwise InvalidGrant"""
    secret = b"harbor"
    store = GrantStore(secret)
    for subject in ("u", "uv", "uvw"):
        first = store.issue(subject, ["view"], 900, rng=_threes).split(".")[0]
        with pytest.raises(InvalidGrant):
            store.check(_signed(secret, first + "\n"), "view", 100)


def test_rule22_part_that_does_not_decode_is_invalid():
    """Rule 22: that decode as base64url [...] otherwise InvalidGrant"""
    secret = b"harbor"
    store = GrantStore(secret)
    first = store.issue("pat", ["view"], 900, rng=_threes).split(".")[0]
    # a part of 4k + 1 characters is not the base64url text of any bytes
    for grant in (first + ".Q", first + ".QUJDR", _signed(secret, "Q"), _signed(secret, "QUJDR")):
        with pytest.raises(InvalidGrant):
            store.check(grant, "view", 100)


def test_rule23_grant_with_a_wrong_signature_is_invalid():
    """Rule 23: the signature matches (hmac.compare_digest) [...] otherwise InvalidGrant"""
    secret = b"harbor"
    store = GrantStore(secret)
    low_first, low_signature = store.issue("pat", ["view"], 900, rng=_threes).split(".")
    high_first = store.issue("pat", ["view", "admin"], 900, rng=_threes).split(".")[0]
    # the payload of one grant with the signature of another
    with pytest.raises(InvalidGrant):
        store.check(high_first + "." + low_signature, "admin", 100)
    # a signature made with another secret
    with pytest.raises(InvalidGrant):
        store.check(_signed(b"harbour", low_first), "view", 100)
    # the characters of the right signature in another order
    with pytest.raises(InvalidGrant):
        store.check(low_first + "." + low_signature[::-1], "view", 100)


def test_rule24_payload_that_is_not_a_json_object_is_invalid():
    """Rule 24: the payload is a JSON object [...] otherwise InvalidGrant"""
    secret = b"harbor"
    store = GrantStore(secret)
    for text in ("7", "null", "true", '"sub"', "[1, 2]", '["sub", "scope", "exp", "jti"]', "not json"):
        with pytest.raises(InvalidGrant):
            store.check(_signed(secret, _b64(text.encode("utf-8"))), "view", 100)


def test_rule25_payload_with_other_keys_than_the_four_is_invalid():
    """Rule 25: with exactly the four keys [...] otherwise InvalidGrant"""
    secret = b"harbor"
    store = GrantStore(secret)
    four = {"sub": "pat", "scope": ["view"], "exp": 900, "jti": "55" * 16}
    one_more = dict(four, aud="api")
    two_more = dict(four, iat=1, nbf=2)
    no_jti = {k: v for k, v in four.items() if k != "jti"}
    no_exp = {k: v for k, v in four.items() if k != "exp"}
    for payload in (one_more, two_more, no_jti, no_exp):
        with pytest.raises(InvalidGrant):
            store.check(_grant(secret, payload), "view", 100)


def test_rule34_revoke_returns_none():
    """Rule 34: revoke(jti: str) -> None"""
    store = GrantStore(b"harbor")
    store.issue("pat", ["view"], 900, rng=_threes)
    assert store.revoke("33" * 16) is None
    assert store.revoke("some other id") is None
