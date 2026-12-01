# task234: API Key Issue and Verify

## Description

In src/solution.py implement three functions using only the Python standard library (secrets, base64, hashlib, hmac, re). `issue_key(prefix: str, rng=secrets.token_bytes) -> tuple[str, dict]` calls rng(24) once, encodes the 24 returned bytes with base64.urlsafe_b64encode, strips any trailing "=" padding, and builds key = prefix + "_" + that 32 character text. It returns (key, record) where record is the dict {"prefix": prefix, "lookup": the first 8 characters after the underscore, "hash": the lowercase hex SHA-256 of the UTF-8 encoding of the full key}. The record must not contain the key or any part of it beyond the 8 character lookup, so keys are never stored in plain text. `prefix` must consist of 2 to 10 lowercase ASCII letters a-z and nothing else (the whole string must match, so a trailing newline is rejected) or issue_key raises ValueError; a prefix that is not a str raises TypeError. `verify_key(key: str, records: list[dict]) -> bool` splits key on its first "_" into prefix and secret part (a key with no "_" returns False), selects the records whose "prefix" equals the prefix and whose "lookup" equals the first 8 characters of the secret part, computes the SHA-256 hex of the full key, and returns True if hmac.compare_digest matches it against the "hash" of any selected record, else False. `revoke(records: list[dict], key: str) -> bool` removes from the list, in place, the record that verifies for key (same selection and constant-time comparison) and returns True, or returns False and leaves the list unchanged when no record matches. Example: with rng = lambda n: bytes(range(n)), issue_key("svc", rng) returns ("svc_AAECAwQFBgcICQoLDA0ODxAREhMUFRYX", {"prefix": "svc", "lookup": "AAECAwQF", "hash": "001ffc6dad11886fe9a95e2e75397d0f3096610c23f0c93874ab173f3b699b4e"}).

## Reference solution (src/solution.py)

```python
"""API keys stored as SHA-256 hashes with a short lookup fragment."""

import base64
import hashlib
import hmac
import re
import secrets

_PREFIX_RE = re.compile(r"[a-z]{2,10}")


def _hash(key: str) -> str:
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def issue_key(prefix: str, rng=secrets.token_bytes) -> tuple:
    if not isinstance(prefix, str):
        raise TypeError("prefix must be str")
    if not _PREFIX_RE.fullmatch(prefix):
        raise ValueError("prefix must match ^[a-z]{2,10}$")
    raw = rng(24)
    body = base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")
    key = prefix + "_" + body
    record = {"prefix": prefix, "lookup": body[:8], "hash": _hash(key)}
    return key, record


def _matching_index(key: str, records: list):
    if not isinstance(key, str) or "_" not in key:
        return None
    prefix, body = key.split("_", 1)
    lookup = body[:8]
    digest = _hash(key)
    for i, record in enumerate(records):
        if record.get("prefix") != prefix or record.get("lookup") != lookup:
            continue
        if hmac.compare_digest(digest, str(record.get("hash", ""))):
            return i
    return None


def verify_key(key: str, records: list) -> bool:
    return _matching_index(key, records) is not None


def revoke(records: list, key: str) -> bool:
    index = _matching_index(key, records)
    if index is None:
        return False
    del records[index]
    return True
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import issue_key, revoke, verify_key

KEY = "svc_AAECAwQFBgcICQoLDA0ODxAREhMUFRYX"
HASH = "001ffc6dad11886fe9a95e2e75397d0f3096610c23f0c93874ab173f3b699b4e"


def seq_rng(n):
    return bytes(range(n))


def const_rng(value):
    return lambda n: bytes([value]) * n


def test_example_from_description():
    key, record = issue_key("svc", seq_rng)
    assert key == KEY
    assert record == {"prefix": "svc", "lookup": "AAECAwQF", "hash": HASH}


def test_issued_key_verifies_against_its_record():
    key, record = issue_key("ab", const_rng(255))
    assert key == "ab_" + "_" * 32
    assert verify_key(key, [record]) is True


def test_record_never_stores_plain_key():
    calls = []

    def rng(n):
        calls.append(n)
        return seq_rng(n)

    key, record = issue_key("svc", rng)
    assert calls == [24]
    assert set(record) == {"prefix", "lookup", "hash"}
    secret_part = key.split("_", 1)[1]
    assert secret_part not in record.values()
    assert secret_part[8:] not in str(record)
    assert len(record["hash"]) == 64


def test_invalid_prefix_raises_value_error():
    for bad in ("a", "abcdefghijk", "ABC", "sv1", "sv-c", ""):
        with pytest.raises(ValueError):
            issue_key(bad, seq_rng)
    assert issue_key("abcdefghij", seq_rng)[1]["prefix"] == "abcdefghij"


def test_tampered_key_is_rejected():
    key, record = issue_key("svc", seq_rng)
    last = key[-1]
    assert verify_key(key[:-1] + ("A" if last != "A" else "B"), [record]) is False
    assert verify_key("svd" + key[3:], [record]) is False
    assert verify_key(key[:4] + "B" + key[5:], [record]) is False
    assert verify_key(key, [record]) is True


def test_non_str_prefix_raises_type_error():
    with pytest.raises(TypeError):
        issue_key(b"svc", seq_rng)


def test_verify_searches_among_many_records():
    records = []
    keys = []
    for v in range(5):
        k, r = issue_key("api", const_rng(v))
        keys.append(k)
        records.append(r)
    assert all(verify_key(k, records) for k in keys)
    assert verify_key(keys[2], records[:2] + records[3:]) is False
    assert verify_key(keys[2], []) is False


def test_key_without_underscore_returns_false():
    key, record = issue_key("svc", seq_rng)
    assert verify_key(key.replace("_", "-"), [record]) is False
    assert verify_key("", [record]) is False


def test_revoke_removes_only_matching_record():
    k1, r1 = issue_key("svc", const_rng(1))
    k2, r2 = issue_key("svc", const_rng(2))
    records = [r1, r2]
    assert revoke(records, k1) is True
    assert records == [r2]
    assert verify_key(k1, records) is False
    assert verify_key(k2, records) is True
    assert revoke(records, k1) is False
    assert records == [r2]


def test_revoke_wrong_key_leaves_list_unchanged():
    k1, r1 = issue_key("svc", seq_rng)
    records = [r1]
    assert revoke(records, k1[:-1] + "Q") is False
    assert revoke(records, "nounderscore") is False
    assert records == [r1]


def test_prefix_with_trailing_newline_is_rejected():
    with pytest.raises(ValueError):
        issue_key("svc\n", lambda n: bytes(range(n)))
    with pytest.raises(ValueError):
        issue_key("s\nvc", lambda n: bytes(range(n)))
```
