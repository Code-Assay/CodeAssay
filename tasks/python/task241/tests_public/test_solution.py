import hashlib

import pytest

from src.solution import merkle_proof, merkle_root, verify_proof


def lh(b):
    return hashlib.sha256(b"\x00" + b).digest()


def nh(left, right):
    return hashlib.sha256(b"\x01" + left + right).digest()


LEAVES = [b"a", b"b", b"c"]


def test_two_leaves_root_is_node_of_leaf_hashes():
    assert merkle_root([b"x", b"y"]) == nh(lh(b"x"), lh(b"y")).hex()


def test_single_leaf_root_is_leaf_hash_and_proof_is_empty():
    assert merkle_root([b"only"]) == lh(b"only").hex()
    assert merkle_proof([b"only"], 0) == []
    assert verify_proof(b"only", [], merkle_root([b"only"])) is True


def test_index_out_of_range_raises_index_error():
    with pytest.raises(IndexError):
        merkle_proof(LEAVES, 3)
    with pytest.raises(IndexError):
        merkle_proof(LEAVES, -1)


def test_proof_for_one_leaf_does_not_verify_another():
    root = merkle_root(LEAVES)
    assert verify_proof(b"b", merkle_proof(LEAVES, 0), root) is False
    assert verify_proof(b"a", merkle_proof(LEAVES, 1), root) is False


def test_invalid_side_or_sibling_raise_value_error():
    with pytest.raises(ValueError):
        verify_proof(b"a", [("0" * 64, "X")], "0" * 64)
    with pytest.raises(ValueError):
        verify_proof(b"a", [("abc", "L")], "0" * 64)


def test_leaf_order_changes_root():
    assert merkle_root([b"a", b"b"]) != merkle_root([b"b", b"a"])


def test_bool_index_and_bytes_sibling_are_rejected():
    with pytest.raises(IndexError):
        merkle_proof(LEAVES, True)
    with pytest.raises(ValueError):
        verify_proof(b"a", [(b"0" * 64, "L")], "0" * 64)
