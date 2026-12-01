import hashlib
import math

import pytest

from src.solution import BloomFilter


def test_worked_example():
    b = BloomFilter(1000, 0.01)
    assert (b.m, b.k) == (9586, 7)
    b.add("apple")
    assert "apple" in b
    assert b.count == 1
    assert b.estimated_false_positive_rate() == pytest.approx(5e-22, rel=0.5)


def test_absent_item_in_empty_filter_is_false():
    b = BloomFilter(100, 0.1)
    assert "x" not in b
    assert b.count == 0
    assert b.estimated_false_positive_rate() == 0.0


def test_invalid_parameters_raise_value_error():
    for cap, err in ((0, 0.1), (True, 0.1), (10, 0.0), (10, 1.0), (10, -0.5), (10, True)):
        with pytest.raises(ValueError):
            BloomFilter(cap, err)


def test_positions_follow_the_specified_double_hashing():
    b = BloomFilter(50, 0.05)
    digest = hashlib.sha256(b"item-1").digest()
    h1 = int.from_bytes(digest[:8], "big")
    h2 = int.from_bytes(digest[8:16], "big")
    b.add("item-1")
    for i in range(b.k):
        pos = (h1 + i * h2) % b.m
        assert b.bits[pos // 8] & (1 << (pos % 8))
    assert sum(bin(byte).count("1") for byte in b.bits) <= b.k


def test_no_false_negatives_over_thousand_items():
    b = BloomFilter(1000, 0.01)
    for i in range(1000):
        b.add(f"present-{i}")
    assert all(f"present-{i}" in b for i in range(1000))
    assert b.count == 1000


def test_union_requires_matching_parameters():
    a = BloomFilter(100, 0.1)
    c = BloomFilter(200, 0.1)
    with pytest.raises(ValueError):
        a.union(c)


def test_measured_false_positive_rate_is_bounded():
    b = BloomFilter(1000, 0.01)
    for i in range(1000):
        b.add(f"in-{i}")
    hits = sum(1 for i in range(10_000) if f"out-{i}" in b)
    assert hits / 10_000 < 0.03


def test_m_and_k_formulas_for_other_parameters():
    b = BloomFilter(10, 0.5)
    assert b.m == math.ceil(-10 * math.log(0.5) / math.log(2) ** 2)
    assert b.k == max(1, round(b.m / 10 * math.log(2)))
    tiny = BloomFilter(1, 0.9)
    assert tiny.k == 1


def test_union_contains_items_of_both_and_sums_counts():
    a = BloomFilter(100, 0.05)
    c = BloomFilter(100, 0.05)
    a.add("left")
    c.add("right")
    u = a.union(c)
    assert "left" in u and "right" in u
    assert u.count == 2
    assert "left" not in c


def test_non_string_items_use_str():
    b = BloomFilter(100, 0.05)
    b.add(42)
    assert "42" in b and 42 in b
    assert b.count == 1


def test_adding_same_item_twice_counts_twice_but_sets_same_bits():
    b = BloomFilter(100, 0.05)
    b.add("dup")
    bits = bytes(b.bits)
    b.add("dup")
    assert bytes(b.bits) == bits
    assert b.count == 2


def test_estimated_rate_increases_with_count():
    b = BloomFilter(100, 0.05)
    rates = []
    for i in range(3):
        b.add(i)
        rates.append(b.estimated_false_positive_rate())
    assert rates[0] < rates[1] < rates[2] < 1


def test_estimated_false_positive_rate_matches_the_formula_after_adds():
    bf = BloomFilter(50, 0.05)
    assert bf.estimated_false_positive_rate() == 0.0
    for i in range(20):
        bf.add(f"item{i}")
    rate = bf.estimated_false_positive_rate()
    expected = (1 - math.exp(-bf.k * 20 / bf.m)) ** bf.k
    assert rate == pytest.approx(expected)
    assert 0 < rate < 1


def test_bit_array_has_ceil_m_over_8_bytes():
    b = BloomFilter(1000, 0.01)
    assert len(b.bits) == (b.m + 7) // 8
    assert len(BloomFilter(1, 0.5).bits) == (BloomFilter(1, 0.5).m + 7) // 8
