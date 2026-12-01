# task291: Fenwick Tree with Lower Bound

## Description

Implement class Fenwick(size: int), a binary indexed tree over indices 0 .. size-1 whose elements start at zero; size must be an int >= 1 (ValueError otherwise). add(index: int, delta) adds delta to one element; get(index) returns one element, taken from a separately kept list of element values rather than as a difference of prefix sums, so it stays exact for floats of mixed magnitude (prefix sums of floats are subject to ordinary floating point rounding); prefix_sum(index) returns the sum of elements 0 .. index inclusive; range_sum(lo, hi) returns the sum of elements lo .. hi inclusive and raises ValueError when lo > hi. lower_bound(target) returns the smallest index whose prefix sum is >= target, or size when no prefix sum reaches target; it assumes every element is non-negative and must descend by powers of two in O(log n) rather than scanning. add raises ValueError when the element would become negative, so elements never go below zero. Every index argument must be an int (bool excluded) in 0 .. size-1, otherwise IndexError. Property total returns the sum of all elements. A test performs 200,000 mixed operations on a size of 100,000 within 2 seconds. Example: f = Fenwick(5); f.add(1, 3); f.add(3, 4); f.prefix_sum(3) == 7; f.range_sum(2, 3) == 4; f.lower_bound(4) == 3; f.lower_bound(8) == 5; f.lower_bound(0) == 0.

## Reference solution (src/solution.py)

```python
class Fenwick:
    """Binary indexed tree with point add, prefix sums, and a log-time lower bound."""

    def __init__(self, size: int) -> None:
        if isinstance(size, bool) or not isinstance(size, int) or size < 1:
            raise ValueError("size must be an int >= 1")
        self._n = size
        self._tree = [0] * (size + 1)
        self._values = [0] * size
        self._top = 1
        while self._top * 2 <= size:
            self._top *= 2

    def _check(self, index: int) -> None:
        if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < self._n:
            raise IndexError("index out of range")

    def get(self, index: int):
        self._check(index)
        return self._values[index]

    def add(self, index: int, delta) -> None:
        self._check(index)
        if self._values[index] + delta < 0:
            raise ValueError("element would become negative")
        self._values[index] += delta
        i = index + 1
        while i <= self._n:
            self._tree[i] += delta
            i += i & -i

    def prefix_sum(self, index: int):
        self._check(index)
        i = index + 1
        total = 0
        while i > 0:
            total += self._tree[i]
            i -= i & -i
        return total

    def range_sum(self, lo: int, hi: int):
        self._check(lo)
        self._check(hi)
        if lo > hi:
            raise ValueError("lo must not exceed hi")
        return self.prefix_sum(hi) - (self.prefix_sum(lo - 1) if lo else 0)

    @property
    def total(self):
        return self.prefix_sum(self._n - 1)

    def lower_bound(self, target) -> int:
        if target <= 0:
            return 0
        pos = 0
        step = self._top
        while step:
            nxt = pos + step
            if nxt <= self._n and self._tree[nxt] < target:
                pos = nxt
                target -= self._tree[nxt]
            step //= 2
        return pos if pos < self._n else self._n
```

## Full test suite (tests/test_solution.py)

```python
import random
import time

import pytest

from src.solution import Fenwick


def test_worked_example():
    f = Fenwick(5)
    f.add(1, 3)
    f.add(3, 4)
    assert f.prefix_sum(3) == 7
    assert f.range_sum(2, 3) == 4
    assert f.lower_bound(4) == 3
    assert f.lower_bound(8) == 5
    assert f.lower_bound(0) == 0


def test_get_and_total():
    f = Fenwick(4)
    f.add(0, 2)
    f.add(3, 5)
    assert f.get(0) == 2 and f.get(1) == 0 and f.get(3) == 5
    assert f.total == 7


def test_size_must_be_positive_int():
    for bad in (0, -1, True, 2.0):
        with pytest.raises(ValueError):
            Fenwick(bad)


def test_lower_bound_boundaries_exact_and_one_more():
    f = Fenwick(6)
    for i, v in enumerate([1, 0, 2, 0, 0, 3]):
        f.add(i, v)
    assert f.lower_bound(1) == 0
    assert f.lower_bound(2) == 2
    assert f.lower_bound(3) == 2
    assert f.lower_bound(4) == 5
    assert f.lower_bound(6) == 5
    assert f.lower_bound(7) == 6


def test_single_element_tree():
    f = Fenwick(1)
    assert f.lower_bound(1) == 1
    f.add(0, 4)
    assert f.prefix_sum(0) == 4
    assert f.lower_bound(4) == 0
    assert f.lower_bound(5) == 1


def test_negative_result_and_bad_range_raise_value_error():
    f = Fenwick(3)
    f.add(0, 1)
    with pytest.raises(ValueError):
        f.add(0, -2)
    assert f.get(0) == 1
    with pytest.raises(ValueError):
        f.range_sum(2, 1)


def test_matches_brute_force_on_random_operations():
    rng = random.Random(7)
    n = 41
    values = [0] * n
    f = Fenwick(n)
    for _ in range(600):
        i = rng.randrange(n)
        d = rng.randint(-values[i], 9)
        values[i] += d
        f.add(i, d)
        assert f.prefix_sum(i) == sum(values[: i + 1])
    lo = rng.randrange(n)
    hi = rng.randrange(lo, n)
    assert f.range_sum(lo, hi) == sum(values[lo: hi + 1])
    for target in range(0, sum(values) + 2):
        expected = next((i for i in range(n) if sum(values[: i + 1]) >= target), n)
        assert f.lower_bound(target) == expected


def test_index_errors():
    f = Fenwick(3)
    for bad in (3, -1, True, 1.0):
        with pytest.raises(IndexError):
            f.get(bad)
        with pytest.raises(IndexError):
            f.add(bad, 1)
        with pytest.raises(IndexError):
            f.prefix_sum(bad)


def test_add_delta_zero_and_subtract_back_to_zero():
    f = Fenwick(2)
    f.add(1, 5)
    f.add(1, 0)
    f.add(1, -5)
    assert f.get(1) == 0
    assert f.total == 0


def test_size_not_power_of_two_lower_bound_reaches_last_index():
    f = Fenwick(7)
    f.add(6, 1)
    assert f.lower_bound(1) == 6
    assert f.lower_bound(2) == 7


def test_speed_200k_operations():
    n = 100_000
    f = Fenwick(n)
    rng = random.Random(2)
    start = time.perf_counter()
    for _ in range(200_000):
        r = rng.random()
        if r < 0.4:
            f.add(rng.randrange(n), rng.randint(0, 3))
        elif r < 0.8:
            f.prefix_sum(rng.randrange(n))
        else:
            f.lower_bound(rng.randint(0, 300_000))
    assert time.perf_counter() - start < 2.0


def test_floats_supported():
    f = Fenwick(3)
    f.add(0, 0.5)
    f.add(2, 0.25)
    assert f.total == pytest.approx(0.75)
    assert f.lower_bound(0.6) == 2


def test_range_sum_single_element_and_from_zero():
    f = Fenwick(4)
    for i, v in enumerate([3, 1, 4, 1]):
        f.add(i, v)
    assert f.range_sum(2, 2) == 4
    assert f.range_sum(0, 3) == 9
    assert f.range_sum(0, 0) == 3


def test_get_is_exact_for_floats_of_mixed_magnitude():
    f = Fenwick(3)
    f.add(0, 1e16)
    f.add(1, 1.0)
    assert f.get(1) == 1.0
    f.add(1, -1.0)
    assert f.get(1) == 0.0
    with pytest.raises(ValueError):
        f.add(1, -1.0)
```
