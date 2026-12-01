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


def test_chain_of_length_one():
    chain = generate_chain(b"seed", 1)
    assert chain == [H1]
    assert len(chain[0]) == 64
    v = OTPVerifier(H1)
    assert v.verify(H1) is False
    assert v.anchor == H1


def test_out_of_order_value_rejected_until_intermediate_seen():
    v = OTPVerifier(H3)
    assert v.verify(H1) is False
    assert v.anchor == H3
    assert v.verify(H2) is True
    assert v.verify(H1) is True
    assert v.anchor == H1


def test_tampered_value_rejected_and_anchor_unchanged():
    v = OTPVerifier(H3)
    flipped = H2[:-1] + ("0" if H2[-1] != "0" else "1")
    assert v.verify(flipped) is False
    assert v.anchor == H3
    assert v.verify(H2) is True


def test_uppercase_hex_is_accepted_and_stored_lowercase():
    v = OTPVerifier(H3.upper())
    assert v.anchor == H3
    assert v.verify(H2.upper()) is True
    assert v.anchor == H2


def test_whitespace_inside_64_characters_is_rejected():
    chain = generate_chain(b"seed", 2)
    for bad in (" " * 64, chain[1][:62] + "  ", chain[1][:32] + " " + chain[1][33:]):
        with pytest.raises(ValueError):
            OTPVerifier(bad)
        with pytest.raises(ValueError):
            OTPVerifier(chain[1]).verify(bad)
