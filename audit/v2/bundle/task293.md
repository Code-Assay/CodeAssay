# task293: Bloom Filter

## Description

Implement class BloomFilter(capacity: int, error_rate: float). capacity must be an int >= 1 (bool excluded) and error_rate a float strictly between 0 and 1, otherwise ValueError. The bit count is m = ceil(-capacity * ln(error_rate) / (ln 2)**2) and the hash count is k = max(1, round(m / capacity * ln 2)); both are exposed as properties m and k. Bits live in a bytearray of ceil(m / 8) bytes, bit i being bit (i % 8) of byte i // 8, exposed as the property bits. The k positions of an item come from hashlib.sha256 of the UTF-8 encoding of str(item): h1 is the first 8 bytes of the digest as a big-endian integer and h2 the next 8 bytes, and position_i = (h1 + i * h2) % m for i in 0 .. k-1. add(item) sets those bits and increments count (the number of add calls); item in filter is True when all k bits are set. union(other) -> BloomFilter returns a new filter with the OR of the bit arrays and the sum of the counts and raises ValueError when m or k differ. estimated_false_positive_rate() -> float returns (1 - exp(-k * count / m)) ** k. A filter never reports a false negative, and for capacity 1000 and error_rate 0.01 the measured false positive rate over 10,000 absent items must stay below 0.03. Example: b = BloomFilter(1000, 0.01) has m == 9586 and k == 7; after b.add('apple'), 'apple' in b is True, b.count == 1, and b.estimated_false_positive_rate() is about 5e-22.

## Reference solution (src/solution.py)

```python
import hashlib
import math


class BloomFilter:
    """Standard Bloom filter with double hashing over SHA-256."""

    def __init__(self, capacity: int, error_rate: float) -> None:
        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 1:
            raise ValueError("capacity must be an int >= 1")
        if isinstance(error_rate, bool) or not isinstance(error_rate, (int, float)) or not 0 < error_rate < 1:
            raise ValueError("error_rate must be strictly between 0 and 1")
        self._m = math.ceil(-capacity * math.log(error_rate) / (math.log(2) ** 2))
        self._k = max(1, round(self._m / capacity * math.log(2)))
        self._bits = bytearray(math.ceil(self._m / 8))
        self.count = 0

    @property
    def m(self) -> int:
        return self._m

    @property
    def k(self) -> int:
        return self._k

    @property
    def bits(self) -> bytearray:
        return self._bits

    def _positions(self, item) -> list:
        digest = hashlib.sha256(str(item).encode("utf-8")).digest()
        h1 = int.from_bytes(digest[:8], "big")
        h2 = int.from_bytes(digest[8:16], "big")
        return [(h1 + i * h2) % self._m for i in range(self._k)]

    def add(self, item) -> None:
        for pos in self._positions(item):
            self._bits[pos // 8] |= 1 << (pos % 8)
        self.count += 1

    def __contains__(self, item) -> bool:
        return all(self._bits[pos // 8] & (1 << (pos % 8)) for pos in self._positions(item))

    def union(self, other: "BloomFilter") -> "BloomFilter":
        if self._m != other._m or self._k != other._k:
            raise ValueError("filters must have the same m and k")
        merged = BloomFilter.__new__(BloomFilter)
        merged._m, merged._k = self._m, self._k
        merged._bits = bytearray(a | b for a, b in zip(self._bits, other._bits))
        merged.count = self.count + other.count
        return merged

    def estimated_false_positive_rate(self) -> float:
        return (1 - math.exp(-self._k * self.count / self._m)) ** self._k
```

## Full test suite (tests/test_solution.py)

```python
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
```
