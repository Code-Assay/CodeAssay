# task237: Hash Chain One-Time Passwords

## Description

In src/solution.py implement Lamport style hash chain one-time passwords using only the Python standard library (hashlib, hmac). `generate_chain(seed: bytes, n: int) -> list[str]` returns the lowercase hex digests [h1, h2, ..., hn] where h1 = sha256(seed) and each h(i+1) = sha256 of the 32 raw bytes bytes.fromhex(h(i)). It raises TypeError if seed is not bytes or bytearray and ValueError if n < 1. `class OTPVerifier` is constructed as `OTPVerifier(anchor_hex: str)` with the last chain value hn as the anchor; it stores the anchor lowercased in the attribute `anchor` and raises ValueError if anchor_hex is not exactly 64 hex characters (every character must be 0-9, a-f, or A-F; whitespace is not allowed even though bytes.fromhex would skip it). `verify(candidate_hex: str) -> bool` raises ValueError if candidate_hex is not exactly 64 hex characters; otherwise it computes sha256(bytes.fromhex(candidate_hex)).hexdigest() and compares it with the current anchor using hmac.compare_digest. On a match it sets anchor to the lowercased candidate and returns True; on a mismatch it leaves the anchor unchanged and returns False. Because the anchor moves, each chain value is accepted at most once, a value already consumed is rejected, and a value further back in the chain than the one directly before the anchor is rejected until the intermediate values are presented in order. Example: generate_chain(b"seed", 3) returns ["19b25856e1c150ca834cffc8b59b23adbd0ec0389e58eb22b3b64768098d002b", "a7e130694166cdb95b1e1bbce3f21e4dbd63f46df42b48c5a1f8295033d57d04", "ddd372d8dc1992ebdd19fc7309f3b7c232ac1a184e1d4a01eacb25660548af57"]; with v = OTPVerifier of the third value, v.verify(second value) is True, v.verify(second value) again is False, and then v.verify(first value) is True.

## Reference solution (src/solution.py)

```python
"""Lamport style hash chain one-time passwords."""

import hashlib
import hmac
import re

_HEX64 = re.compile(r"[0-9a-fA-F]{64}")


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _check_hex(value: str) -> str:
    if not isinstance(value, str) or not _HEX64.fullmatch(value):
        raise ValueError("value must be 64 hex characters")
    return value.lower()


def generate_chain(seed: bytes, n: int) -> list:
    if not isinstance(seed, (bytes, bytearray)):
        raise TypeError("seed must be bytes")
    if n < 1:
        raise ValueError("n must be >= 1")
    chain = [_sha256_hex(bytes(seed))]
    while len(chain) < n:
        chain.append(_sha256_hex(bytes.fromhex(chain[-1])))
    return chain


class OTPVerifier:
    def __init__(self, anchor_hex: str):
        self.anchor = _check_hex(anchor_hex)

    def verify(self, candidate_hex: str) -> bool:
        candidate = _check_hex(candidate_hex)
        digest = _sha256_hex(bytes.fromhex(candidate))
        if hmac.compare_digest(digest, self.anchor):
            self.anchor = candidate
            return True
        return False
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import OTPVerifier, generate_chain

H1 = "19b25856e1c150ca834cffc8b59b23adbd0ec0389e58eb22b3b64768098d002b"
H2 = "a7e130694166cdb95b1e1bbce3f21e4dbd63f46df42b48c5a1f8295033d57d04"
H3 = "ddd372d8dc1992ebdd19fc7309f3b7c232ac1a184e1d4a01eacb25660548af57"


def test_example_from_description():
    assert generate_chain(b"seed", 3) == [H1, H2, H3]
    v = OTPVerifier(H3)
    assert v.verify(H2) is True
    assert v.verify(H2) is False
    assert v.verify(H1) is True


def test_full_chain_consumed_in_reverse_order():
    chain = generate_chain(b"another seed", 6)
    v = OTPVerifier(chain[-1])
    for value in reversed(chain[:-1]):
        assert v.verify(value) is True
    assert v.anchor == chain[0]


def test_chain_of_length_one():
    chain = generate_chain(b"seed", 1)
    assert chain == [H1]
    assert len(chain[0]) == 64
    v = OTPVerifier(H1)
    assert v.verify(H1) is False
    assert v.anchor == H1


def test_invalid_n_raises_value_error():
    with pytest.raises(ValueError):
        generate_chain(b"seed", 0)
    with pytest.raises(ValueError):
        generate_chain(b"seed", -3)


def test_out_of_order_value_rejected_until_intermediate_seen():
    v = OTPVerifier(H3)
    assert v.verify(H1) is False
    assert v.anchor == H3
    assert v.verify(H2) is True
    assert v.verify(H1) is True
    assert v.anchor == H1


def test_invalid_hex_raises_value_error():
    with pytest.raises(ValueError):
        OTPVerifier("zz" * 32)
    with pytest.raises(ValueError):
        OTPVerifier(H3[:-2])
    v = OTPVerifier(H3)
    with pytest.raises(ValueError):
        v.verify(H2 + "00")
    with pytest.raises(ValueError):
        v.verify("g" + H2[1:])
    assert v.anchor == H3


def test_tampered_value_rejected_and_anchor_unchanged():
    v = OTPVerifier(H3)
    flipped = H2[:-1] + ("0" if H2[-1] != "0" else "1")
    assert v.verify(flipped) is False
    assert v.anchor == H3
    assert v.verify(H2) is True


def test_non_bytes_seed_raises_type_error():
    with pytest.raises(TypeError):
        generate_chain("seed", 3)
    with pytest.raises(TypeError):
        generate_chain(None, 3)


def test_uppercase_hex_is_accepted_and_stored_lowercase():
    v = OTPVerifier(H3.upper())
    assert v.anchor == H3
    assert v.verify(H2.upper()) is True
    assert v.anchor == H2


def test_chain_links_are_sha256_of_raw_bytes_not_hex_text():
    import hashlib
    chain = generate_chain(b"seed", 2)
    assert chain[1] == hashlib.sha256(bytes.fromhex(chain[0])).hexdigest()
    assert chain[1] != hashlib.sha256(chain[0].encode()).hexdigest()
    assert generate_chain(bytearray(b"seed"), 2) == chain


def test_whitespace_inside_64_characters_is_rejected():
    chain = generate_chain(b"seed", 2)
    for bad in (" " * 64, chain[1][:62] + "  ", chain[1][:32] + " " + chain[1][33:]):
        with pytest.raises(ValueError):
            OTPVerifier(bad)
        with pytest.raises(ValueError):
            OTPVerifier(chain[1]).verify(bad)
```
