# task290: Segment Tree Range Sum

## Description

Implement class SegmentTree(values: list[int | float]) that supports range sums with point updates. values must be a non-empty list (ValueError otherwise) of numbers (TypeError for a non-number, bool included). n is len(values). set(index: int, value) replaces one element; add(index: int, delta) adds to one element; a value or delta that is not a number (bool included) raises TypeError; get(index) returns the current element; query(lo: int, hi: int) returns the sum of the elements with indices lo <= i < hi, so query(0, n) equals the total and query(k, k) is 0. lowest_prefix(target) returns the smallest index i such that the sum of elements 0 .. i inclusive is >= target, or -1 when the total is smaller than target; it assumes all elements are non-negative and must descend the tree in O(log n) rather than scan. set, add, and get raise IndexError for an index outside 0 .. n-1 (negative indices are not accepted); query raises ValueError when lo > hi or when lo < 0 or hi > n. The tree is built in O(n) and every operation runs in O(log n); a test performs 100,000 mixed operations on 50,000 elements within 2 seconds. Property total returns the sum of all elements. Example: t = SegmentTree([1, 3, 5, 7]); t.query(1, 3) == 8; t.set(1, 10); t.query(0, 4) == 23; t.lowest_prefix(11) == 1; t.lowest_prefix(24) == -1.

## Reference solution (src/solution.py)

```python
class SegmentTree:
    """Iterative segment tree over a fixed-size array with range sums."""

    def __init__(self, values: list) -> None:
        if not isinstance(values, list) or not values:
            raise ValueError("values must be a non-empty list")
        for v in values:
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                raise TypeError("values must be numbers")
        self._n = len(values)
        self._size = 1
        while self._size < self._n:
            self._size *= 2
        self._tree = [0] * (2 * self._size)
        self._tree[self._size:self._size + self._n] = values
        for i in range(self._size - 1, 0, -1):
            self._tree[i] = self._tree[2 * i] + self._tree[2 * i + 1]

    def _check(self, index: int) -> None:
        if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < self._n:
            raise IndexError("index out of range")

    def set(self, index: int, value) -> None:
        self._check(index)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("value must be a number")
        i = index + self._size
        self._tree[i] = value
        i //= 2
        while i:
            self._tree[i] = self._tree[2 * i] + self._tree[2 * i + 1]
            i //= 2

    def add(self, index: int, delta) -> None:
        if isinstance(delta, bool) or not isinstance(delta, (int, float)):
            raise TypeError("delta must be a number")
        self.set(index, self.get(index) + delta)

    def get(self, index: int):
        self._check(index)
        return self._tree[index + self._size]

    def query(self, lo: int, hi: int):
        if lo > hi or lo < 0 or hi > self._n:
            raise ValueError("invalid range")
        total = 0
        lo += self._size
        hi += self._size
        while lo < hi:
            if lo & 1:
                total += self._tree[lo]
                lo += 1
            if hi & 1:
                hi -= 1
                total += self._tree[hi]
            lo //= 2
            hi //= 2
        return total

    @property
    def total(self):
        return self._tree[1]

    def lowest_prefix(self, target) -> int:
        if self._tree[1] < target:
            return -1
        i = 1
        while i < self._size:
            if self._tree[2 * i] >= target:
                i = 2 * i
            else:
                target -= self._tree[2 * i]
                i = 2 * i + 1
        return i - self._size
```

## Full test suite (tests/test_solution.py)

```python
import random
import time

import pytest

from src.solution import SegmentTree


def test_worked_example():
    t = SegmentTree([1, 3, 5, 7])
    assert t.query(1, 3) == 8
    t.set(1, 10)
    assert t.query(0, 4) == 23
    assert t.lowest_prefix(11) == 1
    assert t.lowest_prefix(24) == -1


def test_add_and_get():
    t = SegmentTree([2, 2, 2])
    t.add(2, 5)
    assert t.get(2) == 7
    assert t.total == 11


def test_empty_values_raise_value_error():
    with pytest.raises(ValueError):
        SegmentTree([])


def test_query_boundaries_and_empty_range():
    t = SegmentTree([4, 1, 9])
    assert t.query(0, 3) == 14
    assert t.query(2, 2) == 0
    assert t.query(2, 3) == 9


def test_single_element_tree():
    t = SegmentTree([5])
    assert t.query(0, 1) == 5
    assert t.lowest_prefix(5) == 0
    assert t.lowest_prefix(6) == -1


def test_invalid_query_ranges_raise_value_error():
    t = SegmentTree([1, 2, 3])
    for lo, hi in ((2, 1), (-1, 2), (0, 4)):
        with pytest.raises(ValueError):
            t.query(lo, hi)


def test_lowest_prefix_with_zeros_and_exact_boundary():
    t = SegmentTree([0, 0, 3, 0, 2])
    assert t.lowest_prefix(1) == 2
    assert t.lowest_prefix(3) == 2
    assert t.lowest_prefix(4) == 4
    assert t.lowest_prefix(0) == 0


def test_index_errors_and_negative_index():
    t = SegmentTree([1, 2])
    for bad in (2, -1, True):
        with pytest.raises(IndexError):
            t.get(bad)
        with pytest.raises(IndexError):
            t.set(bad, 0)


def test_matches_brute_force_on_random_operations():
    rng = random.Random(3)
    values = [rng.randint(0, 20) for _ in range(37)]
    t = SegmentTree(list(values))
    for _ in range(500):
        if rng.random() < 0.5:
            i = rng.randrange(37)
            v = rng.randint(0, 20)
            values[i] = v
            t.set(i, v)
        else:
            lo = rng.randint(0, 37)
            hi = rng.randint(lo, 37)
            assert t.query(lo, hi) == sum(values[lo:hi])
    for target in range(0, sum(values) + 2):
        expected = next((i for i in range(37) if sum(values[:i + 1]) >= target), -1)
        assert t.lowest_prefix(target) == expected


def test_non_number_values_raise_type_error():
    with pytest.raises(TypeError):
        SegmentTree([1, "2"])
    with pytest.raises(TypeError):
        SegmentTree([True])
    with pytest.raises(TypeError):
        SegmentTree([1]).set(0, "x")


def test_floats_are_supported():
    t = SegmentTree([0.5, 0.25, 0.25])
    assert t.query(0, 3) == pytest.approx(1.0)
    assert t.lowest_prefix(0.7) == 1


def test_non_power_of_two_size_and_speed():
    n = 50_000
    t = SegmentTree([1] * n)
    rng = random.Random(1)
    start = time.perf_counter()
    for _ in range(100_000):
        if rng.random() < 0.5:
            t.set(rng.randrange(n), rng.randint(0, 5))
        else:
            t.query(rng.randrange(n), n)
    assert time.perf_counter() - start < 2.0
    assert t.query(0, n) == t.total


def test_add_rejects_bool_and_non_number_delta():
    t = SegmentTree([1, 2])
    with pytest.raises(TypeError):
        t.add(0, True)
    with pytest.raises(TypeError):
        t.add(1, "x")
    assert t.get(0) == 1 and t.total == 3
```
