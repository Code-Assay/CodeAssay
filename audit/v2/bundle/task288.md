# task288: Empirical Distribution

## Description

Implement class EmpiricalDistribution(samples: list[float]) that sorts a copy of the samples once at construction. cdf(x) -> float returns the fraction of samples that are <= x. sf(x) -> float returns 1 - cdf(x). quantile(q) -> float for q in [0, 1] uses linear interpolation between order statistics: with n samples sorted ascending, position p = (n - 1) * q, and the result is sorted[floor(p)] + (p - floor(p)) * (sorted[floor(p) + 1] - sorted[floor(p)]), so quantile(0) is the minimum and quantile(1) the maximum; when p is a whole number the result is exactly sorted[p] with no interpolation term, so an infinite neighbor does not change it. iqr() -> quantile(0.75) - quantile(0.25). ecdf_points() -> list[tuple[float, float]] lists each distinct sample value ascending with its cdf value. Properties n (sample count), min, max, and mean. Errors raise ValueError: an empty samples list, a NaN sample, or q outside [0, 1] (a bool q also raises ValueError); a sample that is not an int or float (bool included) raises TypeError. Example: for samples [1, 2, 3, 4]: cdf(2) == 0.5, cdf(2.5) == 0.5, cdf(0) == 0.0, quantile(0.5) == 2.5, quantile(0.25) == 1.75, iqr() == 1.5, and ecdf_points() == [(1, 0.25), (2, 0.5), (3, 0.75), (4, 1.0)].

## Reference solution (src/solution.py)

```python
import bisect
import math


class EmpiricalDistribution:
    """Empirical CDF and interpolated quantiles over a fixed sample."""

    def __init__(self, samples: list) -> None:
        if not isinstance(samples, list) or not samples:
            raise ValueError("samples must be a non-empty list")
        for s in samples:
            if isinstance(s, bool) or not isinstance(s, (int, float)):
                raise TypeError("samples must be int or float")
            if isinstance(s, float) and math.isnan(s):
                raise ValueError("NaN sample")
        self._sorted = sorted(samples)
        self.n = len(samples)

    def cdf(self, x) -> float:
        return bisect.bisect_right(self._sorted, x) / self.n

    def sf(self, x) -> float:
        return 1 - self.cdf(x)

    def quantile(self, q) -> float:
        if isinstance(q, bool) or not isinstance(q, (int, float)) or not 0 <= q <= 1:
            raise ValueError("q must be in [0, 1]")
        p = (self.n - 1) * q
        lo = math.floor(p)
        if lo >= self.n - 1:
            return float(self._sorted[-1])
        frac = p - lo
        if frac == 0:
            return float(self._sorted[lo])
        return self._sorted[lo] + frac * (self._sorted[lo + 1] - self._sorted[lo])

    def iqr(self) -> float:
        return self.quantile(0.75) - self.quantile(0.25)

    def ecdf_points(self) -> list:
        points = []
        for i, value in enumerate(self._sorted):
            if i + 1 == self.n or self._sorted[i + 1] != value:
                points.append((value, (i + 1) / self.n))
        return points

    @property
    def min(self):
        return self._sorted[0]

    @property
    def max(self):
        return self._sorted[-1]

    @property
    def mean(self) -> float:
        return sum(self._sorted) / self.n
```

## Full test suite (tests/test_solution.py)

```python
import math

import pytest

from src.solution import EmpiricalDistribution


def test_worked_example():
    d = EmpiricalDistribution([1, 2, 3, 4])
    assert d.cdf(2) == 0.5
    assert d.cdf(2.5) == 0.5
    assert d.cdf(0) == 0.0
    assert d.quantile(0.5) == 2.5
    assert d.quantile(0.25) == 1.75
    assert d.iqr() == 1.5
    assert d.ecdf_points() == [(1, 0.25), (2, 0.5), (3, 0.75), (4, 1.0)]


def test_quantile_endpoints_are_min_and_max():
    d = EmpiricalDistribution([9, 3, 7])
    assert d.quantile(0) == 3
    assert d.quantile(1) == 9
    assert d.min == 3 and d.max == 9 and d.n == 3


def test_empty_samples_raise_value_error():
    with pytest.raises(ValueError):
        EmpiricalDistribution([])


def test_duplicates_collapse_in_ecdf_points_and_cdf_counts_all():
    d = EmpiricalDistribution([2, 2, 2, 5])
    assert d.ecdf_points() == [(2, 0.75), (5, 1.0)]
    assert d.cdf(2) == 0.75
    assert d.sf(2) == 0.25


def test_single_sample():
    d = EmpiricalDistribution([4.5])
    assert d.quantile(0.3) == 4.5
    assert d.cdf(4.5) == 1.0 and d.cdf(4.4) == 0.0
    assert d.iqr() == 0.0
    assert d.mean == 4.5


def test_q_outside_range_raises_value_error():
    d = EmpiricalDistribution([1, 2])
    for q in (-0.01, 1.01, True):
        with pytest.raises(ValueError):
            d.quantile(q)


def test_interpolation_between_order_statistics():
    d = EmpiricalDistribution([10, 20, 40])
    assert d.quantile(0.5) == 20
    assert d.quantile(0.75) == 30.0
    assert d.quantile(0.1) == pytest.approx(12.0)


def test_nan_and_non_number_samples_rejected():
    with pytest.raises(ValueError):
        EmpiricalDistribution([1.0, math.nan])
    with pytest.raises(TypeError):
        EmpiricalDistribution([1, "2"])
    with pytest.raises(TypeError):
        EmpiricalDistribution([True])


def test_input_list_is_not_modified():
    data = [3, 1, 2]
    EmpiricalDistribution(data)
    assert data == [3, 1, 2]


def test_cdf_above_max_and_below_min():
    d = EmpiricalDistribution([5, 6])
    assert d.cdf(100) == 1.0
    assert d.sf(100) == 0.0
    assert d.cdf(-100) == 0.0


def test_mean_and_iqr_on_larger_sample():
    d = EmpiricalDistribution(list(range(1, 101)))
    assert d.mean == 50.5
    assert d.quantile(0.25) == 25.75
    assert d.quantile(0.75) == 75.25
    assert d.iqr() == 49.5


def test_whole_number_positions_return_the_order_statistic_even_beside_infinity():
    d = EmpiricalDistribution([1, float("inf")])
    assert d.quantile(0) == 1.0
    assert d.quantile(1) == math.inf
    assert EmpiricalDistribution([1, 2, 3]).quantile(0.5) == 2.0


def test_bool_q_raises_value_error():
    with pytest.raises(ValueError):
        EmpiricalDistribution([1, 2]).quantile(False)
```
