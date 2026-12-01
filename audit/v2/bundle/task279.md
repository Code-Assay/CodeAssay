# task279: Online Statistics Accumulator

## Description

Implement class RunningStats that accumulates numbers one at a time with Welford's online algorithm and never stores the samples themselves; it keeps only the count, the running mean, the running sum of squared deviations, the minimum, and the maximum. RunningStats() starts empty. add(x: float) -> None accepts an int or a float; a bool or any other type raises TypeError. Read-only properties: count (int), mean (float, raises ValueError when count is 0), variance (population variance, sum of squared deviations divided by count, returns 0.0 when count < 2), sample_variance (sum of squared deviations divided by count - 1, returns None when count < 2), std (math.sqrt of variance, so 0.0 when count < 2), min and max (raise ValueError when count is 0). merge(other: RunningStats) -> RunningStats returns a new accumulator equal to one that received both sample sets, computed with the parallel formula: n = na + nb, delta = mean_b - mean_a, mean = mean_a + delta * nb / n, m2 = m2_a + m2_b + delta * delta * na * nb / n, min and max are the smaller and larger of the two; merging with an empty accumulator copies the other one, and neither operand is modified. merge with an argument that is not a RunningStats raises TypeError. Worked example: after add of 2, 4, 4, 4, 5, 5, 7, 9 the count is 8, mean is 5.0, variance is 4.0, std is 2.0, sample_variance is 32 / 7, min is 2, and max is 9.

## Reference solution (src/solution.py)

```python
import math


class RunningStats:
    """Welford accumulator: count, mean, and sum of squared deviations only."""

    def __init__(self) -> None:
        self._n = 0
        self._mean = 0.0
        self._m2 = 0.0
        self._min = None
        self._max = None

    def add(self, x: float) -> None:
        if isinstance(x, bool) or not isinstance(x, (int, float)):
            raise TypeError("x must be an int or a float")
        self._n += 1
        delta = x - self._mean
        self._mean += delta / self._n
        self._m2 += delta * (x - self._mean)
        self._min = x if self._min is None else min(self._min, x)
        self._max = x if self._max is None else max(self._max, x)

    @property
    def count(self) -> int:
        return self._n

    @property
    def mean(self) -> float:
        if self._n == 0:
            raise ValueError("mean of an empty accumulator")
        return self._mean

    @property
    def variance(self) -> float:
        return self._m2 / self._n if self._n >= 2 else 0.0

    @property
    def sample_variance(self) -> float | None:
        return self._m2 / (self._n - 1) if self._n >= 2 else None

    @property
    def std(self) -> float:
        return math.sqrt(self.variance)

    @property
    def min(self) -> float:
        if self._n == 0:
            raise ValueError("min of an empty accumulator")
        return self._min

    @property
    def max(self) -> float:
        if self._n == 0:
            raise ValueError("max of an empty accumulator")
        return self._max

    def merge(self, other: "RunningStats") -> "RunningStats":
        if not isinstance(other, RunningStats):
            raise TypeError("other must be a RunningStats")
        merged = RunningStats()
        merged._n = self._n + other._n
        if merged._n == 0:
            return merged
        delta = other._mean - self._mean
        merged._mean = self._mean + delta * other._n / merged._n
        merged._m2 = self._m2 + other._m2 + delta * delta * self._n * other._n / merged._n
        lows = [s._min for s in (self, other) if s._n]
        highs = [s._max for s in (self, other) if s._n]
        merged._min, merged._max = min(lows), max(highs)
        return merged
```

## Full test suite (tests/test_solution.py)

```python
import random
import statistics

import pytest

from src.solution import RunningStats


def filled(values):
    stats = RunningStats()
    for v in values:
        stats.add(v)
    return stats


def test_worked_example_from_description():
    stats = filled([2, 4, 4, 4, 5, 5, 7, 9])
    assert stats.count == 8
    assert stats.mean == 5.0
    assert stats.variance == 4.0
    assert stats.std == 2.0
    assert stats.sample_variance == pytest.approx(32 / 7)
    assert stats.min == 2
    assert stats.max == 9


def test_merge_of_two_small_streams_matches_direct_computation():
    merged = filled([1, 2, 3]).merge(filled([10, 20]))
    both = [1, 2, 3, 10, 20]
    assert merged.count == 5
    assert merged.mean == pytest.approx(statistics.mean(both))
    assert merged.variance == pytest.approx(statistics.pvariance(both))
    assert merged.sample_variance == pytest.approx(statistics.variance(both))
    assert merged.min == 1
    assert merged.max == 20


def test_empty_accumulator_values():
    stats = RunningStats()
    assert stats.count == 0
    assert stats.variance == 0.0
    assert stats.std == 0.0
    assert stats.sample_variance is None


def test_single_element():
    stats = filled([-3.5])
    assert stats.count == 1
    assert stats.mean == -3.5
    assert stats.variance == 0.0
    assert stats.sample_variance is None
    assert stats.min == -3.5
    assert stats.max == -3.5


def test_mean_of_empty_raises_value_error():
    with pytest.raises(ValueError):
        RunningStats().mean


def test_add_non_number_raises_type_error():
    stats = RunningStats()
    with pytest.raises(TypeError):
        stats.add("4")
    with pytest.raises(TypeError):
        stats.add(True)
    with pytest.raises(TypeError):
        stats.add(None)
    assert stats.count == 0


def test_no_list_of_samples_is_kept():
    rng = random.Random(1)
    stats = filled([rng.gauss(0, 1) for _ in range(10_000)])
    stored = list(getattr(stats, "__dict__", {}).values())
    for cls in type(stats).__mro__:
        slots = getattr(cls, "__slots__", ())
        for name in ((slots,) if isinstance(slots, str) else slots):
            if name not in ("__dict__", "__weakref__") and hasattr(stats, name):
                stored.append(getattr(stats, name))
    for value in stored:
        assert not isinstance(value, (list, tuple, set, dict, bytearray))
    assert stats.count == 10_000


def test_merge_of_two_large_streams_matches_direct_computation():
    rng = random.Random(7)
    a = [rng.uniform(-100, 100) for _ in range(10_000)]
    b = [rng.gauss(50, 5) for _ in range(10_000)]
    merged = filled(a).merge(filled(b))
    both = a + b
    assert merged.count == 20_000
    assert abs(merged.mean - statistics.fmean(both)) < 1e-9
    assert abs(merged.variance - statistics.pvariance(both)) < 1e-9
    assert abs(merged.sample_variance - statistics.variance(both)) < 1e-9
    assert merged.min == min(both)
    assert merged.max == max(both)


def test_min_and_max_of_empty_raise_value_error():
    with pytest.raises(ValueError):
        RunningStats().min
    with pytest.raises(ValueError):
        RunningStats().max


def test_sample_variance_boundary_at_count_two():
    stats = filled([1])
    assert stats.sample_variance is None
    stats.add(3)
    assert stats.sample_variance == 2.0
    assert stats.variance == 1.0
    assert stats.std == 1.0


def test_merge_returns_new_object_and_leaves_operands_unchanged():
    left = filled([1, 2, 3])
    empty = RunningStats()
    merged = left.merge(empty)
    assert merged is not left and merged is not empty
    assert merged.count == 3 and merged.mean == 2.0 and merged.variance == pytest.approx(2 / 3)
    assert left.count == 3 and empty.count == 0
    other_way = empty.merge(left)
    assert other_way.count == 3 and other_way.min == 1 and other_way.max == 3
    assert empty.merge(RunningStats()).count == 0


def test_merge_with_non_accumulator_raises_type_error():
    with pytest.raises(TypeError):
        filled([1]).merge([1, 2])
```
