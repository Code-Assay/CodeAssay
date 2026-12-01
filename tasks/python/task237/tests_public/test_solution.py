import pytest

from src.solution import OTPVerifier, generate_chain

H1 = "19b25856e1c150ca834cffc8b59b23adbd0ec0389e58eb22b3b64768098d002b"
H2 = "a7e130694166cdb95b1e1bbce3f21e4dbd63f46df42b48c5a1f8295033d57d04"
H3 = "ddd372d8dc1992ebdd19fc7309f3b7c232ac1a184e1d4a01eacb25660548af57"


def test_full_chain_consumed_in_reverse_order():
    chain = generate_chain(b"another seed", 6)
    v = OTPVerifier(chain[-1])
    for value in reversed(chain[:-1]):
        assert v.verify(value) is True
    assert v.anchor == chain[0]


def test_invalid_n_raises_value_error():
    with pytest.raises(ValueError):
        generate_chain(b"seed", 0)
    with pytest.raises(ValueError):
        generate_chain(b"seed", -3)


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


def test_non_bytes_seed_raises_type_error():
    with pytest.raises(TypeError):
        generate_chain("seed", 3)
    with pytest.raises(TypeError):
        generate_chain(None, 3)


def test_chain_links_are_sha256_of_raw_bytes_not_hex_text():
    import hashlib
    chain = generate_chain(b"seed", 2)
    assert chain[1] == hashlib.sha256(bytes.fromhex(chain[0])).hexdigest()
    assert chain[1] != hashlib.sha256(chain[0].encode()).hexdigest()
    assert generate_chain(bytearray(b"seed"), 2) == chain
