# task297: Interval Stabbing Queries

## Description

Implement class IntervalIndex(intervals: list[tuple[float, float]]) over closed intervals [start, end]. Construction validates every interval: an entry that is not a tuple or list of exactly two items raises TypeError, a bound that is not an int or float raises TypeError (bool is not a number), a NaN or infinite bound raises ValueError, and start > end raises ValueError. stab(point) -> list[int] returns the input indices of all intervals containing the point, ascending. overlapping(lo, hi) -> list[int] returns the indices of intervals that intersect the closed range [lo, hi] (touching at an endpoint counts), ascending; lo > hi raises ValueError. add(start, end) -> int appends an interval, validates it, and returns its index. covered_length() -> float returns the total length of the union of all intervals. Both query methods must avoid scanning intervals that cannot match: keep the intervals sorted by start with bisect and a prefix maximum of ends, so that a stab query stops scanning once a prefix maximum is below the point; a test with 50,000 intervals and 1,000 stab queries must finish within 2 seconds. Example: idx = IntervalIndex([(1, 5), (4, 8), (10, 12)]); idx.stab(4.5) == [0, 1]; idx.stab(9) == []; idx.overlapping(9, 11) == [2]; idx.overlapping(5, 10) == [0, 1, 2]; idx.covered_length() == 9.

## Reference solution (src/solution.py)

```python
import bisect
import math


def _check(start, end) -> None:
    for v in (start, end):
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise TypeError("interval bounds must be numbers")
        if isinstance(v, float) and not math.isfinite(v):
            raise ValueError("interval bounds must be finite")
    if start > end:
        raise ValueError("start must not exceed end")


def _pair(item) -> tuple:
    if not isinstance(item, (tuple, list)) or len(item) != 2:
        raise TypeError("each interval must be a (start, end) pair")
    return item[0], item[1]


class IntervalIndex:
    """Closed intervals indexed for stabbing and overlap queries."""

    def __init__(self, intervals: list) -> None:
        self._intervals: list = []
        for item in intervals:
            start, end = _pair(item)
            _check(start, end)
            self._intervals.append((start, end))
        self._rebuild()

    def _rebuild(self) -> None:
        order = sorted(range(len(self._intervals)), key=lambda i: (self._intervals[i][0], i))
        self._starts = [self._intervals[i][0] for i in order]
        self._order = order
        self._prefix_max = []
        running = float("-inf")
        for i in order:
            running = max(running, self._intervals[i][1])
            self._prefix_max.append(running)

    def add(self, start, end) -> int:
        _check(start, end)
        self._intervals.append((start, end))
        self._rebuild()
        return len(self._intervals) - 1

    def _candidates(self, hi):
        """Indices (in sorted order) of intervals with start <= hi, scanned from
        the right and stopped once the prefix maximum of ends drops below lo."""
        return bisect.bisect_right(self._starts, hi)

    def overlapping(self, lo, hi) -> list:
        if lo > hi:
            raise ValueError("lo must not exceed hi")
        found = []
        pos = self._candidates(hi) - 1
        while pos >= 0 and self._prefix_max[pos] >= lo:
            i = self._order[pos]
            if self._intervals[i][1] >= lo:
                found.append(i)
            pos -= 1
        return sorted(found)

    def stab(self, point) -> list:
        return self.overlapping(point, point)

    def covered_length(self) -> float:
        total = 0.0
        current_start = current_end = None
        for pos in range(len(self._order)):
            start, end = self._intervals[self._order[pos]]
            if current_end is None or start > current_end:
                if current_end is not None:
                    total += current_end - current_start
                current_start, current_end = start, end
            else:
                current_end = max(current_end, end)
        if current_end is not None:
            total += current_end - current_start
        return float(total)
```

## Full test suite (tests/test_solution.py)

```python
import random
import time

import pytest

from src.solution import IntervalIndex

BASE = [(1, 5), (4, 8), (10, 12)]


def test_worked_example():
    idx = IntervalIndex(BASE)
    assert idx.stab(4.5) == [0, 1]
    assert idx.stab(9) == []
    assert idx.overlapping(9, 11) == [2]
    assert idx.overlapping(5, 10) == [0, 1, 2]
    assert idx.covered_length() == 9


def test_endpoints_are_inclusive():
    idx = IntervalIndex(BASE)
    assert idx.stab(1) == [0]
    assert idx.stab(5) == [0, 1]
    assert idx.stab(12) == [2]
    assert idx.overlapping(12, 20) == [2]
    assert idx.overlapping(8, 10) == [1, 2]


def test_invalid_intervals_raise():
    with pytest.raises(ValueError):
        IntervalIndex([(5, 1)])
    with pytest.raises(TypeError):
        IntervalIndex([(True, 2)])
    with pytest.raises(TypeError):
        IntervalIndex([("1", 2)])
    with pytest.raises(ValueError):
        IntervalIndex(BASE).overlapping(3, 2)


def test_add_returns_index_and_is_queryable():
    idx = IntervalIndex(BASE)
    assert idx.add(0, 100) == 3
    assert idx.stab(9) == [3]
    assert idx.covered_length() == 100


def test_empty_index_and_point_intervals():
    idx = IntervalIndex([])
    assert idx.stab(0) == [] and idx.covered_length() == 0.0
    idx = IntervalIndex([(3, 3)])
    assert idx.stab(3) == [0] and idx.stab(3.1) == [] and idx.covered_length() == 0.0


def test_add_invalid_interval_does_not_change_index():
    idx = IntervalIndex(BASE)
    with pytest.raises(ValueError):
        idx.add(9, 8)
    assert idx.stab(8.5) == []


def test_matches_brute_force_on_random_data():
    rng = random.Random(5)
    intervals = []
    for _ in range(200):
        a = rng.uniform(0, 100)
        intervals.append((a, a + rng.uniform(0, 10)))
    idx = IntervalIndex(intervals)
    for _ in range(300):
        p = rng.uniform(-5, 110)
        assert idx.stab(p) == [i for i, (s, e) in enumerate(intervals) if s <= p <= e]
        lo = rng.uniform(-5, 110)
        hi = lo + rng.uniform(0, 5)
        assert idx.overlapping(lo, hi) == [i for i, (s, e) in enumerate(intervals) if s <= hi and e >= lo]


def test_covered_length_merges_nested_and_touching_intervals():
    assert IntervalIndex([(0, 10), (2, 3), (10, 15)]).covered_length() == 15
    assert IntervalIndex([(0, 1), (2, 3)]).covered_length() == 2
    assert IntervalIndex([(0, 4), (1, 2), (3, 6), (8, 9)]).covered_length() == 7


def test_stab_returns_input_indices_not_sorted_positions():
    idx = IntervalIndex([(10, 20), (0, 30), (15, 16)])
    assert idx.stab(15) == [0, 1, 2]
    assert idx.stab(25) == [1]


def test_large_index_is_fast():
    rng = random.Random(3)
    intervals = []
    for _ in range(50_000):
        a = rng.uniform(0, 1_000_000)
        intervals.append((a, a + rng.uniform(0, 50)))
    idx = IntervalIndex(intervals)
    start = time.perf_counter()
    for _ in range(1_000):
        idx.stab(rng.uniform(0, 1_000_000))
    assert time.perf_counter() - start < 2.0


def test_negative_and_integer_bounds():
    idx = IntervalIndex([(-10, -5), (-6, 0)])
    assert idx.stab(-6) == [0, 1]
    assert idx.overlapping(-100, -10) == [0]
    assert idx.covered_length() == 10


def test_covered_length_sums_three_disjoint_groups():
    index = IntervalIndex([(0, 1), (10, 12), (20, 23)])
    assert index.covered_length() == 6
    index.add(11, 15)
    assert index.covered_length() == 1 + 5 + 3


def test_non_finite_bounds_and_malformed_entries_are_rejected():
    for bad in (float("nan"), float("inf")):
        with pytest.raises(ValueError):
            IntervalIndex([(0, bad)])
        with pytest.raises(ValueError):
            IntervalIndex([(bad, 0)])
    for bad in ([(1, 2, 3)], [(1,)], [5], ["ab"]):
        with pytest.raises(TypeError):
            IntervalIndex(bad)
    idx = IntervalIndex([(0, 1)])
    with pytest.raises(ValueError):
        idx.add(float("nan"), 1)
    assert idx.stab(0.5) == [0]
```
