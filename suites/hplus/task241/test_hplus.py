import hashlib

import pytest

from src.solution import merkle_proof, merkle_root, verify_proof


def test_rule09_single_leaf_root_is_its_leaf_hash():
    """Rule 9: a single leaf's root is its leaf hash"""
    assert merkle_root([b"solo leaf"]) == hashlib.sha256(b"\x00" + b"solo leaf").hexdigest()
    assert merkle_root([b"z" * 40]) == hashlib.sha256(b"\x00" + b"z" * 40).hexdigest()


def test_rule16_single_leaf_has_an_empty_proof():
    """Rule 16: a single leaf has an empty proof"""
    assert list(merkle_proof([b"solo leaf"], 0)) == []
    assert list(merkle_proof([b"z" * 40], 0)) == []


def test_rule17_index_out_of_range_raises_index_error():
    """Rule 17: an index outside 0 .. len(leaves) - 1 raises IndexError"""
    leaves = [b"p", b"q", b"r", b"s", b"t"]
    for index in (5, 6, 20, -1, -4):
        with pytest.raises(IndexError):
            merkle_proof(leaves, index)
    with pytest.raises(IndexError):
        merkle_proof([b"p", b"q"], 2)


def test_rule21_unknown_side_raises_value_error():
    """Rule 21: raises ValueError for a side other than 'L' or 'R'"""
    leaves = [b"n1", b"n2", b"n3", b"n4"]
    root = merkle_root(leaves)
    proof = merkle_proof(leaves, 1)
    for side in ("l", "r", "left", "LR", ""):
        with pytest.raises(ValueError):
            verify_proof(b"n2", [(proof[0][0], side), proof[1]], root)
    with pytest.raises(ValueError):
        verify_proof(b"n2", [proof[0], (proof[1][0], "Q")], root)


def test_rule22_sibling_of_another_length_raises_value_error():
    """Rule 22: or a sibling that is not exactly 64 hex characters"""
    root = merkle_root([b"n1", b"n2"])
    sibling = hashlib.sha256(b"\x00" + b"n2").hexdigest()
    for bad in (sibling[:62], sibling + "00", sibling * 2, ""):
        with pytest.raises(ValueError):
            verify_proof(b"n1", [(bad, "R")], root)


def test_rule23_sibling_with_other_characters_raises_value_error():
    """Rule 23: a sibling that is not [...] hex characters 0-9, a-f"""
    root = merkle_root([b"n1", b"n2"])
    for bad in ("g" * 64, "0x" + "a" * 62, "a" * 63 + "z"):
        with pytest.raises(ValueError):
            verify_proof(b"n1", [(bad, "R")], root)


def test_rule24_uppercase_sibling_is_accepted():
    """Rule 24: or A-F"""
    leaves = [b"n1", b"n2", b"n3"]
    root = merkle_root(leaves)
    proof = merkle_proof(leaves, 1)
    upper = [(sibling.upper(), side) for sibling, side in proof]
    assert verify_proof(b"n2", upper, root) is True


def test_rule26_other_leaf_types_raise_type_error():
    """Rule 26: Elements of leaves and the leaf given to verify_proof must be bytes; [...] any other type raises TypeError"""
    with pytest.raises(TypeError):
        merkle_root([b"n1", memoryview(b"n2")])
    with pytest.raises(TypeError):
        merkle_proof([memoryview(b"n1"), b"n2"], 1)
    with pytest.raises(TypeError):
        verify_proof(memoryview(b"n1"), [], merkle_root([b"n1"]))
    with pytest.raises(TypeError):
        merkle_root([b"n1", 7])
