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
