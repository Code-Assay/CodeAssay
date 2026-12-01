# task410: Rolling Window Statistics

## Description

Implement class RollingStats(window: int) that keeps the last window values pushed. window must be an int >= 1 (bool excluded; ValueError). push(x: float) -> None appends a value (int or float, bool excluded; TypeError otherwise; a NaN or infinite value raises ValueError and is not held, so every held value is finite) and drops the oldest when more than window values are held. The properties count, mean, min, max, and std describe the values currently held: count is their number; mean is their arithmetic mean; min and max are the smallest and largest; std is the population standard deviation, computed as sqrt(mean of squares minus square of mean) with a negative rounding residue clamped to 0. Reading mean, min, max, or std while no value is held raises ValueError. min and max must be maintained with monotonic deques so that each push costs amortized O(1) and each read O(1); mean and std must come from running sums, not from rescanning the window. values() -> list[float] returns the held values oldest first. Example: r = RollingStats(3); after pushing 1, 2, 3, 4 the window holds [2, 3, 4], r.mean == 3.0, r.min == 2, r.max == 4, r.count == 3 and r.std == pytest-approx sqrt(2/3).

## Reference solution (src/solution.py)

```python
import math
from collections import deque


class RollingStats:
    def __init__(self, window: int):
        if isinstance(window, bool) or not isinstance(window, int) or window < 1:
            raise ValueError("window must be an int >= 1")
        self.window = window
        self._values = deque()
        self._min = deque()  # (index, value) increasing values
        self._max = deque()  # (index, value) decreasing values
        self._sum = 0.0
        self._sum_sq = 0.0
        self._pushed = 0

    def push(self, x) -> None:
        if isinstance(x, bool) or not isinstance(x, (int, float)):
            raise TypeError("x must be a number")
        if not math.isfinite(x):
            raise ValueError("x must be finite")
        index = self._pushed
        self._pushed += 1
        self._values.append(x)
        self._sum += x
        self._sum_sq += x * x
        if len(self._values) > self.window:
            old = self._values.popleft()
            self._sum -= old
            self._sum_sq -= old * old
        oldest = index - self.window
        while self._min and self._min[-1][1] >= x:
            self._min.pop()
        self._min.append((index, x))
        while self._max and self._max[-1][1] <= x:
            self._max.pop()
        self._max.append((index, x))
        while self._min[0][0] <= oldest:
            self._min.popleft()
        while self._max[0][0] <= oldest:
            self._max.popleft()

    def _require(self) -> None:
        if not self._values:
            raise ValueError("no values held")

    @property
    def count(self) -> int:
        return len(self._values)

    @property
    def mean(self) -> float:
        self._require()
        return self._sum / len(self._values)

    @property
    def min(self):
        self._require()
        return self._min[0][1]

    @property
    def max(self):
        self._require()
        return self._max[0][1]

    @property
    def std(self) -> float:
        self._require()
        n = len(self._values)
        mean = self._sum / n
        variance = self._sum_sq / n - mean * mean
        return math.sqrt(max(variance, 0.0))

    def values(self) -> list:
        return list(self._values)
```

## Full test suite (tests/test_solution.py)

```python
import math
import random
import statistics

import pytest

from src.solution import RollingStats


def test_worked_example():
    r = RollingStats(3)
    for x in (1, 2, 3, 4):
        r.push(x)
    assert r.values() == [2, 3, 4]
    assert r.mean == 3.0 and r.min == 2 and r.max == 4 and r.count == 3
    assert r.std == pytest.approx(math.sqrt(2 / 3))


def test_empty_window_raises_but_count_is_zero():
    r = RollingStats(2)
    assert r.count == 0 and r.values() == []
    for name in ("mean", "min", "max", "std"):
        with pytest.raises(ValueError):
            getattr(r, name)


def test_invalid_window_and_values():
    for bad in (0, -1, True, 2.0):
        with pytest.raises(ValueError):
            RollingStats(bad)
    r = RollingStats(2)
    for bad in ("1", None, True):
        with pytest.raises(TypeError):
            r.push(bad)
    assert r.count == 0


def test_window_of_one():
    r = RollingStats(1)
    for x in (5, -1, 7):
        r.push(x)
        assert r.mean == x and r.min == x and r.max == x and r.std == 0.0
    assert r.values() == [7]


def test_min_max_track_expiry():
    r = RollingStats(3)
    for x in (9, 1, 5):
        r.push(x)
    assert (r.min, r.max) == (1, 9)
    r.push(4)
    assert (r.min, r.max) == (1, 5)
    r.push(2)
    assert (r.min, r.max) == (2, 5)
    r.push(3)
    assert (r.min, r.max) == (2, 4)


def test_duplicate_values_do_not_break_min_max():
    r = RollingStats(2)
    for x in (3, 3, 3, 1, 1):
        r.push(x)
    assert (r.min, r.max) == (1, 1)
    r.push(8)
    assert (r.min, r.max) == (1, 8)
    r.push(8)
    assert (r.min, r.max) == (8, 8)


def test_matches_naive_computation_on_random_data():
    rng = random.Random(3)
    for window in (1, 4, 17):
        r = RollingStats(window)
        history = []
        for _ in range(300):
            x = rng.choice([rng.uniform(-50, 50), rng.randint(-5, 5)])
            r.push(x)
            history.append(x)
            held = history[-window:]
            assert r.values() == held
            assert r.count == len(held)
            assert r.mean == pytest.approx(statistics.fmean(held), abs=1e-9)
            assert r.min == min(held) and r.max == max(held)
            assert r.std == pytest.approx(statistics.pstdev(held), abs=1e-6)


def test_std_is_never_negative_zero_or_nan():
    r = RollingStats(3)
    for x in (0.1, 0.1, 0.1):
        r.push(x)
    assert r.std == 0.0 and not math.isnan(r.std)


def test_values_returns_copy():
    r = RollingStats(3)
    r.push(1)
    got = r.values()
    got.append(99)
    assert r.values() == [1]


def test_mixed_int_and_float_mean():
    r = RollingStats(4)
    for x in (1, 2.5, 3, 3.5):
        r.push(x)
    assert r.mean == 2.5 and r.min == 1 and r.max == 3.5


def test_non_finite_values_are_rejected_and_not_held():
    r = RollingStats(1)
    r.push(1)
    for bad in (float("inf"), float("-inf"), float("nan")):
        with pytest.raises(ValueError):
            r.push(bad)
    assert r.values() == [1] and r.count == 1
    assert r.mean == 1.0 and r.std == 0.0 and r.min == 1 and r.max == 1
```
