# task284: Streaming Median

## Description

Implement class StreamingMedian() that maintains the median of a stream of numbers with two heaps and lazy deletion, so that add and median run in O(log n) amortized time. add(x) inserts a number; x must be an int or float that is not a bool and not NaN, otherwise ValueError. median is a property that returns the middle value when the count is odd and the mean of the two middle values (as a float) when the count is even; it raises ValueError when the stream is empty. count is the number of values currently in the stream. remove(x) removes one occurrence of x and raises KeyError when x is not present; removal must not rebuild the heaps from scratch (use a deferred-deletion map and discard stale heap tops when they surface). The class must not keep a sorted list of all values: a test performs 10,000 random adds and 2,000 random removes and checks the median against a sorted copy after every 100 operations, within a 2 second budget. Example: after add(5), add(15), add(1), add(3) the median is 4.0; after remove(15) it is 3; after remove(1) and remove(3) it is 5; count is then 1.

## Reference solution (src/solution.py)

```python
import heapq
import math


class StreamingMedian:
    """Two-heap running median with per-heap lazy deletion."""

    def __init__(self) -> None:
        self._low: list = []       # max-heap via negation; the smaller half
        self._high: list = []      # min-heap; the larger half
        self._low_size = 0         # live elements in each heap
        self._high_size = 0
        self._dead_low: dict = {}  # value -> deferred removals still inside _low
        self._dead_high: dict = {}

    @staticmethod
    def _check(x) -> None:
        if isinstance(x, bool) or not isinstance(x, (int, float)) or (isinstance(x, float) and math.isnan(x)):
            raise ValueError("value must be a non-NaN number")

    @staticmethod
    def _prune(heap: list, dead: dict, sign: int) -> None:
        while heap and dead.get(sign * heap[0], 0):
            value = sign * heapq.heappop(heap)
            dead[value] -= 1
            if dead[value] == 0:
                del dead[value]

    def _rebalance(self) -> None:
        self._prune(self._low, self._dead_low, -1)
        self._prune(self._high, self._dead_high, 1)
        if self._low_size > self._high_size + 1:
            heapq.heappush(self._high, -heapq.heappop(self._low))
            self._low_size -= 1
            self._high_size += 1
        elif self._high_size > self._low_size:
            heapq.heappush(self._low, -heapq.heappop(self._high))
            self._high_size -= 1
            self._low_size += 1
        self._prune(self._low, self._dead_low, -1)
        self._prune(self._high, self._dead_high, 1)

    def add(self, x) -> None:
        self._check(x)
        self._prune(self._low, self._dead_low, -1)
        if not self._low or x <= -self._low[0]:
            heapq.heappush(self._low, -x)
            self._low_size += 1
        else:
            heapq.heappush(self._high, x)
            self._high_size += 1
        self._rebalance()

    def remove(self, x) -> None:
        self._check(x)
        if self._low.count(-x) - self._dead_low.get(x, 0) > 0:
            self._dead_low[x] = self._dead_low.get(x, 0) + 1
            self._low_size -= 1
        elif self._high.count(x) - self._dead_high.get(x, 0) > 0:
            self._dead_high[x] = self._dead_high.get(x, 0) + 1
            self._high_size -= 1
        else:
            raise KeyError(x)
        self._rebalance()

    @property
    def count(self) -> int:
        return self._low_size + self._high_size

    @property
    def median(self):
        if self.count == 0:
            raise ValueError("empty stream")
        self._prune(self._low, self._dead_low, -1)
        self._prune(self._high, self._dead_high, 1)
        if self._low_size > self._high_size:
            return -self._low[0]
        return (-self._low[0] + self._high[0]) / 2
```

## Full test suite (tests/test_solution.py)

```python
import math
import random
import statistics
import time

import pytest

from src.solution import StreamingMedian


def test_worked_example():
    s = StreamingMedian()
    for x in (5, 15, 1, 3):
        s.add(x)
    assert s.median == 4.0
    s.remove(15)
    assert s.median == 3
    s.remove(1)
    s.remove(3)
    assert s.median == 5
    assert s.count == 1


def test_single_and_two_values():
    s = StreamingMedian()
    s.add(7)
    assert s.median == 7
    s.add(9)
    assert s.median == 8.0
    assert s.count == 2


def test_empty_median_raises_value_error():
    with pytest.raises(ValueError):
        StreamingMedian().median


def test_duplicates_removed_one_at_a_time():
    s = StreamingMedian()
    for x in (2, 2, 2, 8):
        s.add(x)
    assert s.median == 2.0
    s.remove(2)
    assert s.median == 2.0
    s.remove(2)
    assert s.median == 5.0
    assert s.count == 2


def test_remove_absent_value_raises_key_error():
    s = StreamingMedian()
    s.add(1)
    with pytest.raises(KeyError):
        s.remove(2)
    s.remove(1)
    with pytest.raises(KeyError):
        s.remove(1)
    assert s.count == 0


def test_nan_bool_and_str_raise_value_error():
    s = StreamingMedian()
    for bad in (math.nan, True, "3"):
        with pytest.raises(ValueError):
            s.add(bad)


def test_matches_sorted_copy_under_random_adds_and_removes():
    rng = random.Random(11)
    s = StreamingMedian()
    values = []
    start = time.perf_counter()
    for i in range(12_000):
        if values and i % 6 == 5:
            x = values.pop(rng.randrange(len(values)))
            s.remove(x)
        else:
            x = rng.randint(-500, 500)
            values.append(x)
            s.add(x)
        if i % 100 == 0 and values:
            assert s.median == statistics.median(values)
            assert s.count == len(values)
    assert time.perf_counter() - start < 2.0


def test_no_sorted_list_of_all_values_is_kept():
    s = StreamingMedian()
    for x in range(50):
        s.add(x)
    stored = list(getattr(s, "__dict__", {}).values())
    for cls in type(s).__mro__:
        slots = getattr(cls, "__slots__", ())
        for name in ((slots,) if isinstance(slots, str) else slots):
            if name not in ("__dict__", "__weakref__") and hasattr(s, name):
                stored.append(getattr(s, name))
    assert all(list(v) != sorted(range(50)) for v in stored if isinstance(v, (list, tuple)))
    assert s.median == 24.5 and s.count == 50


def test_removing_the_current_median_shifts_it():
    s = StreamingMedian()
    for x in (1, 2, 3, 4, 5):
        s.add(x)
    s.remove(3)
    assert s.median == 3.0
    s.remove(4)
    assert s.median == 2


def test_floats_and_negative_values():
    s = StreamingMedian()
    for x in (-1.5, 0.5, 2.5):
        s.add(x)
    assert s.median == 0.5
    s.add(-10)
    assert s.median == -0.5


def test_remove_everything_then_add_again():
    s = StreamingMedian()
    for x in (4, 8):
        s.add(x)
    s.remove(4)
    s.remove(8)
    with pytest.raises(ValueError):
        s.median
    s.add(1)
    assert s.median == 1 and s.count == 1


def test_removing_the_same_value_twice_raises_key_error():
    low_side = StreamingMedian()
    for x in (1, 2, 3, 4, 5):
        low_side.add(x)
    low_side.remove(1)
    assert low_side.median == 3.5
    with pytest.raises(KeyError):
        low_side.remove(1)
    assert low_side.count == 4
    high_side = StreamingMedian()
    for x in (1, 2, 3, 4, 5):
        high_side.add(x)
    high_side.remove(5)
    assert high_side.median == 2.5
    with pytest.raises(KeyError):
        high_side.remove(5)
    assert high_side.count == 4
```
