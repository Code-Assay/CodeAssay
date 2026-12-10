import hashlib
import math

import pytest

from src.solution import BloomFilter


def _positions(item, m, k):
    """The k positions of a string item as the description states them."""
    digest = hashlib.sha256(item.encode("utf-8")).digest()
    h1 = int.from_bytes(digest[:8], "big")
    h2 = int.from_bytes(digest[8:16], "big")
    return [(h1 + i * h2) % m for i in range(k)]


def _bit(bloom, position):
    """Bit number position of the bit array: bit (position % 8) of byte position // 8."""
    return (bloom.bits[position // 8] >> (position % 8)) & 1


def test_rule01_capacity_of_another_type_raises_value_error():
    """Rule 1: capacity must be an int [...] otherwise ValueError"""
    for capacity in (2.5, 10.0, "100"):
        with pytest.raises(ValueError):
            BloomFilter(capacity, 0.1)


def test_rule04_error_rate_of_another_type_raises_value_error():
    """Rule 4: error_rate a float [...] otherwise ValueError"""
    for error_rate in ("0.1", None):
        with pytest.raises(ValueError):
            BloomFilter(10, error_rate)


def test_rule09_hash_count_is_at_least_one():
    """Rule 9: k = max(1,"""
    # m is 22 and 24 here, so round(m / capacity * ln 2) is 0
    assert BloomFilter(100, 0.9).k == 1
    assert BloomFilter(50, 0.8).k == 1


def test_rule10_bits_is_a_bytearray():
    """Rule 10: Bits live in a bytearray"""
    bloom = BloomFilter(64, 0.1)
    assert isinstance(bloom.bits, bytearray)
    bloom.add("pear")
    assert isinstance(bloom.bits, bytearray)


def test_rule11_bit_array_has_ceil_m_over_8_bytes():
    """Rule 11: of ceil(m / 8) bytes"""
    # by the formula of the description the first three have m = 48, 64 and 624 (multiples of 8),
    # the last two m = 307 and 1629
    for capacity, error_rate in ((10, 0.1), (19, 0.2), (100, 0.05), (64, 0.1), (200, 0.02)):
        bloom = BloomFilter(capacity, error_rate)
        assert len(bloom.bits) == math.ceil(bloom.m / 8)


def test_rule12_bit_i_is_bit_i_mod_8_of_byte_i_div_8():
    """Rule 12: bit i being bit (i % 8) of byte i // 8"""
    bloom = BloomFilter(200, 0.02)
    for item in ("north", "south"):
        bloom.add(item)
        for position in _positions(item, bloom.m, bloom.k):
            assert (bloom.bits[position // 8] >> (position % 8)) & 1 == 1


def test_rule13_single_position_is_h1_of_the_sha256_digest_modulo_m():
    """Rule 13: The k positions of an item come from hashlib.sha256

    Shared with rule 16: h1 is the first 8 bytes of the digest
    and with rule 17: as a big-endian integer
    """
    bloom = BloomFilter(200, 0.5)
    assert bloom.k == 1  # one hash, so the only position of an item is h1 % m
    for item in ("alder", "birch", "cedar", "dogwood"):
        digest = hashlib.sha256(item.encode("utf-8")).digest()
        position = int.from_bytes(digest[:8], "big") % bloom.m
        bloom.add(item)
        assert _bit(bloom, position) == 1


def test_rule14_non_ascii_item_is_encoded_as_utf8():
    """Rule 14: of the UTF-8 encoding"""
    bloom = BloomFilter(300, 0.01)
    for item in ("caf\u00e9", "\u65e5\u672c\u8a9e", "\u00fcber"):
        bloom.add(item)
        for position in _positions(item, bloom.m, bloom.k):
            assert _bit(bloom, position) == 1


def test_rule15_non_string_items_are_hashed_as_their_str():
    """Rule 15: of str(item)"""
    bloom = BloomFilter(300, 0.01)
    for item in (7, 2.5, (1, 2), None):
        bloom.add(item)
        for position in _positions(str(item), bloom.m, bloom.k):
            assert _bit(bloom, position) == 1
        assert str(item) in bloom
        assert item in bloom


def test_rule18_all_k_positions_follow_h1_plus_i_times_h2_modulo_m():
    """Rule 18: and h2 the next 8 bytes

    Shared with rule 19: position_i = (h1 + i * h2) % m
    and with rule 20: for i in 0 .. k-1
    """
    bloom = BloomFilter(300, 0.01)
    assert bloom.k >= 2
    for item in ("alder", "birch", "cedar"):
        digest = hashlib.sha256(item.encode("utf-8")).digest()
        h1 = int.from_bytes(digest[:8], "big")
        h2 = int.from_bytes(digest[8:16], "big")
        bloom.add(item)
        for i in range(bloom.k):
            assert _bit(bloom, (h1 + i * h2) % bloom.m) == 1


def test_rule24_union_returns_a_new_filter():
    """Rule 24: union(other) -> BloomFilter returns a new filter"""
    a = BloomFilter(200, 0.02)
    c = BloomFilter(200, 0.02)
    a.add("north")
    c.add("south")
    u = a.union(c)
    assert isinstance(u, BloomFilter)
    assert u is not a
    assert u is not c


def test_rule27_union_of_filters_with_another_m_raises_value_error():
    """Rule 27: and raises ValueError when m [...] differ"""
    # by the formulas of the description both have k = 4, with m = 624 and m = 1871
    a = BloomFilter(100, 0.05)
    c = BloomFilter(300, 0.05)
    with pytest.raises(ValueError):
        a.union(c)
    with pytest.raises(ValueError):
        c.union(a)


def test_rule28_union_of_filters_with_another_k_raises_value_error():
    """Rule 28: and raises ValueError when [...] k differ"""
    # by the formulas of the description both have m = 15, with k = 1 and k = 2
    a = BloomFilter(10, 0.5)
    c = BloomFilter(5, 0.25)
    with pytest.raises(ValueError):
        a.union(c)
    with pytest.raises(ValueError):
        c.union(a)
    # both have m = 19, with k = 4 and k = 1
    d = BloomFilter(3, 0.05)
    e = BloomFilter(13, 0.5)
    with pytest.raises(ValueError):
        d.union(e)
