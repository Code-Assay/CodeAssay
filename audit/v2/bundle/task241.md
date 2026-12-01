# task241: Merkle Root and Inclusion Proof

## Description

Implement merkle_root(leaves: list[bytes]) -> str, merkle_proof(leaves: list[bytes], index: int) -> list[tuple[str, str]], and verify_proof(leaf: bytes, proof: list[tuple[str, str]], root_hex: str) -> bool using hashlib.sha256 with domain separation: a leaf hash is sha256(b'\x00' + leaf) and an internal node hash is sha256(b'\x01' + left + right) where left and right are the raw 32-byte digests of the children. Levels are built bottom up from the leaf hashes in list order; when a level has an odd number of nodes the last node is paired with a copy of itself. merkle_root returns the root digest as lowercase hex; a single leaf's root is its leaf hash; an empty list raises ValueError. merkle_proof returns, from the leaf level up to the level below the root, one (sibling_hex, side) pair per level where side is 'L' when the sibling is the left child and 'R' when it is the right child; the duplicated last node is its own sibling with side 'R'; a single leaf has an empty proof; an index outside 0 .. len(leaves) - 1 raises IndexError. verify_proof recomputes the leaf hash, folds the proof with the same node rule, and returns True only when the result equals root_hex; it returns False for a wrong leaf, a wrong root, a tampered sibling, or a wrong side, and raises ValueError for a side other than 'L' or 'R' or a sibling that is not exactly 64 hex characters 0-9, a-f, or A-F (whitespace inside the 64 characters is rejected). Elements of leaves and the leaf given to verify_proof must be bytes; bytearray or any other type raises TypeError. Example: merkle_root([b'a', b'b', b'c']) == 'e9636069c740c9ff51625b01a0b040396d265a9b920cc6febdfa5ecc9f58ecce'.

## Reference solution (src/solution.py)

```python
import hashlib
import re

_HEX64 = re.compile(r"[0-9a-fA-F]{64}")


def _leaf_hash(leaf: bytes) -> bytes:
    if not isinstance(leaf, bytes):
        raise TypeError("leaves must be bytes")
    return hashlib.sha256(b"\x00" + leaf).digest()


def _node_hash(left: bytes, right: bytes) -> bytes:
    return hashlib.sha256(b"\x01" + left + right).digest()


def _levels(leaves: list[bytes]) -> list[list[bytes]]:
    if not leaves:
        raise ValueError("leaves must not be empty")
    level = [_leaf_hash(leaf) for leaf in leaves]
    levels = [level]
    while len(level) > 1:
        if len(level) % 2 == 1:
            level = level + [level[-1]]
            levels[-1] = level
        level = [_node_hash(level[i], level[i + 1]) for i in range(0, len(level), 2)]
        levels.append(level)
    return levels


def merkle_root(leaves: list[bytes]) -> str:
    return _levels(leaves)[-1][0].hex()


def merkle_proof(leaves: list[bytes], index: int) -> list[tuple[str, str]]:
    levels = _levels(leaves)
    if not isinstance(index, int) or isinstance(index, bool) or not 0 <= index < len(leaves):
        raise IndexError("leaf index out of range")
    proof = []
    for level in levels[:-1]:
        sibling = index ^ 1
        side = "L" if sibling < index else "R"
        proof.append((level[sibling].hex(), side))
        index //= 2
    return proof


def verify_proof(leaf: bytes, proof: list[tuple[str, str]], root_hex: str) -> bool:
    current = _leaf_hash(leaf)
    for sibling_hex, side in proof:
        if side not in ("L", "R"):
            raise ValueError("side must be 'L' or 'R'")
        if not isinstance(sibling_hex, str) or not _HEX64.fullmatch(sibling_hex):
            raise ValueError("sibling must be 64 hex characters")
        sibling = bytes.fromhex(sibling_hex)
        current = _node_hash(sibling, current) if side == "L" else _node_hash(current, sibling)
    return current.hex() == root_hex
```

## Full test suite (tests/test_solution.py)

```python
import hashlib

import pytest

from src.solution import merkle_proof, merkle_root, verify_proof


def lh(b):
    return hashlib.sha256(b"\x00" + b).digest()


def nh(left, right):
    return hashlib.sha256(b"\x01" + left + right).digest()


LEAVES = [b"a", b"b", b"c"]


def test_worked_example_three_leaves_with_duplication():
    a, b, c = lh(b"a"), lh(b"b"), lh(b"c")
    assert merkle_root(LEAVES) == nh(nh(a, b), nh(c, c)).hex()


def test_two_leaves_root_is_node_of_leaf_hashes():
    assert merkle_root([b"x", b"y"]) == nh(lh(b"x"), lh(b"y")).hex()


def test_empty_leaves_raise_value_error():
    with pytest.raises(ValueError):
        merkle_root([])
    with pytest.raises(ValueError):
        merkle_proof([], 0)


def test_single_leaf_root_is_leaf_hash_and_proof_is_empty():
    assert merkle_root([b"only"]) == lh(b"only").hex()
    assert merkle_proof([b"only"], 0) == []
    assert verify_proof(b"only", [], merkle_root([b"only"])) is True


def test_proof_sides_and_duplicate_sibling():
    a, b, c = lh(b"a"), lh(b"b"), lh(b"c")
    assert merkle_proof(LEAVES, 0) == [(b.hex(), "R"), (nh(c, c).hex(), "R")]
    assert merkle_proof(LEAVES, 1) == [(a.hex(), "L"), (nh(c, c).hex(), "R")]
    assert merkle_proof(LEAVES, 2) == [(c.hex(), "R"), (nh(a, b).hex(), "L")]


def test_index_out_of_range_raises_index_error():
    with pytest.raises(IndexError):
        merkle_proof(LEAVES, 3)
    with pytest.raises(IndexError):
        merkle_proof(LEAVES, -1)


def test_every_leaf_proof_verifies_against_root():
    leaves = [bytes([i]) * 3 for i in range(7)]
    root = merkle_root(leaves)
    for i, leaf in enumerate(leaves):
        assert verify_proof(leaf, merkle_proof(leaves, i), root) is True


def test_proof_for_one_leaf_does_not_verify_another():
    root = merkle_root(LEAVES)
    assert verify_proof(b"b", merkle_proof(LEAVES, 0), root) is False
    assert verify_proof(b"a", merkle_proof(LEAVES, 1), root) is False


def test_tampered_root_sibling_or_side_fails():
    root = merkle_root(LEAVES)
    proof = merkle_proof(LEAVES, 0)
    assert verify_proof(b"a", proof, "0" * 64) is False
    bad_sibling = [("f" * 64, proof[0][1])] + proof[1:]
    assert verify_proof(b"a", bad_sibling, root) is False
    flipped = [(proof[0][0], "L")] + proof[1:]
    assert verify_proof(b"a", flipped, root) is False


def test_invalid_side_or_sibling_raise_value_error():
    with pytest.raises(ValueError):
        verify_proof(b"a", [("0" * 64, "X")], "0" * 64)
    with pytest.raises(ValueError):
        verify_proof(b"a", [("abc", "L")], "0" * 64)


def test_non_bytes_leaf_raises_type_error():
    with pytest.raises(TypeError):
        merkle_root([b"a", "b"])
    with pytest.raises(TypeError):
        verify_proof("a", [], "0" * 64)


def test_leaf_order_changes_root():
    assert merkle_root([b"a", b"b"]) != merkle_root([b"b", b"a"])


def test_duplication_applies_at_upper_levels_too():
    leaves = [b"1", b"2", b"3", b"4", b"5"]
    l = [lh(x) for x in leaves]
    n12, n34, n55 = nh(l[0], l[1]), nh(l[2], l[3]), nh(l[4], l[4])
    expected = nh(nh(n12, n34), nh(n55, n55)).hex()
    assert merkle_root(leaves) == expected


def test_bool_index_and_bytes_sibling_are_rejected():
    with pytest.raises(IndexError):
        merkle_proof(LEAVES, True)
    with pytest.raises(ValueError):
        verify_proof(b"a", [(b"0" * 64, "L")], "0" * 64)


def test_bytearray_leaf_and_whitespace_sibling_are_rejected():
    with pytest.raises(TypeError):
        merkle_root([bytearray(b"a")])
    with pytest.raises(TypeError):
        verify_proof(bytearray(b"a"), [], merkle_root([b"a"]))
    root = merkle_root([b"a", b"b"])
    proof = merkle_proof([b"a", b"b"], 0)
    bad = proof[0][0][:62] + "  "
    with pytest.raises(ValueError):
        verify_proof(b"a", [(bad, proof[0][1])], root)
```
