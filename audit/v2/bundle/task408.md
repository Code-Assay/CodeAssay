# task408: Histogram Equal-Frequency Binning

## Description

Implement quantile_bins(values: list[float], k: int) -> list[tuple[float, float]] and assign(values: list[float], bins: list[tuple[float, float]]) -> list[int]. quantile_bins sorts the values and computes k + 1 edges e_0 <= e_1 <= ... <= e_k where e_i is the quantile at fraction i / k using linear interpolation between order statistics (with n sorted values, the position is (n - 1) * i / k, and the quantile is s[floor] + (s[floor + 1] - s[floor]) * fraction), so e_0 is the minimum and e_k the maximum. It returns the k bins as (e_{i-1}, e_i) pairs. values must be a non-empty list of int or float (bool excluded; TypeError otherwise, and ValueError when empty), and k must be an int >= 1 (bool excluded) that does not exceed the number of distinct values (ValueError). assign returns, for each value, the index of the first bin whose right edge is greater than the value, except that a value equal to the last right edge belongs to the last bin; a value below the first left edge or above the last right edge raises ValueError. bins must be a non-empty list of contiguous pairs, each left edge equal to the previous right edge and every right edge at least its left edge (ValueError). Values given to either function must be finite; a NaN or infinite value raises ValueError. Example: quantile_bins([1, 2, 3, 4, 5, 6, 7, 8], 4) == [(1.0, 2.75), (2.75, 4.5), (4.5, 6.25), (6.25, 8.0)] and assign([1, 2.75, 5, 8], that) == [0, 1, 2, 3].

## Reference solution (src/solution.py)

```python
import math


def _check_values(values) -> list:
    if not isinstance(values, list) or any(
        isinstance(v, bool) or not isinstance(v, (int, float)) for v in values
    ):
        raise TypeError("values must be a list of int or float")
    if not values:
        raise ValueError("values must not be empty")
    if any(not math.isfinite(v) for v in values):
        raise ValueError("values must be finite")
    return sorted(float(v) for v in values)


def _quantile(sorted_values: list, fraction: float) -> float:
    position = (len(sorted_values) - 1) * fraction
    lower = math.floor(position)
    upper = min(lower + 1, len(sorted_values) - 1)
    frac = position - lower
    return sorted_values[lower] + (sorted_values[upper] - sorted_values[lower]) * frac


def quantile_bins(values: list, k: int) -> list:
    data = _check_values(values)
    if isinstance(k, bool) or not isinstance(k, int) or k < 1:
        raise ValueError("k must be an int >= 1")
    if k > len(set(data)):
        raise ValueError("k must not exceed the number of distinct values")
    edges = [_quantile(data, i / k) for i in range(k + 1)]
    return [(edges[i - 1], edges[i]) for i in range(1, k + 1)]


def assign(values: list, bins: list) -> list:
    if not isinstance(bins, list) or not bins or any(
        not isinstance(b, tuple) or len(b) != 2 for b in bins
    ):
        raise ValueError("bins must be a non-empty list of pairs")
    edges = [bins[0][0]] + [b[1] for b in bins]
    if any(b[0] != edges[i] for i, b in enumerate(bins)) or any(
        edges[i] > edges[i + 1] for i in range(len(edges) - 1)
    ):
        raise ValueError("bins must be contiguous and in non-decreasing order")
    result = []
    for value in values:
        if not math.isfinite(value):
            raise ValueError(f"value {value} is not finite")
        if value < edges[0] or value > edges[-1]:
            raise ValueError(f"value {value} is outside the bins")
        if value == edges[-1]:
            result.append(len(bins) - 1)
            continue
        for index, b in enumerate(bins):
            if value < b[1]:
                result.append(index)
                break
    return result
```

## Full test suite (tests/test_solution.py)

```python
import random

import pytest

from src.solution import assign, quantile_bins


def test_worked_example():
    bins = quantile_bins([1, 2, 3, 4, 5, 6, 7, 8], 4)
    assert bins == [(1.0, 2.75), (2.75, 4.5), (4.5, 6.25), (6.25, 8.0)]
    assert assign([1, 2.75, 5, 8], bins) == [0, 1, 2, 3]


def test_single_bin_and_single_value():
    assert quantile_bins([3, 1, 2], 1) == [(1.0, 3.0)]
    assert quantile_bins([5], 1) == [(5.0, 5.0)]
    assert assign([5], [(5.0, 5.0)]) == [0]


def test_edges_are_min_and_max_and_float():
    bins = quantile_bins([10, 0, 5], 2)
    assert bins[0][0] == 0.0 and bins[-1][1] == 10.0
    assert all(isinstance(e, float) for b in bins for e in b)
    assert bins == [(0.0, 5.0), (5.0, 10.0)]


def test_interpolated_edges():
    assert quantile_bins([1, 2, 3, 4], 3) == [(1.0, 2.0), (2.0, 3.0), (3.0, 4.0)]
    assert quantile_bins([1, 2, 3, 4, 5], 2) == [(1.0, 3.0), (3.0, 5.0)]
    assert quantile_bins([0, 2, 4, 6, 8, 10], 4) == [(0.0, 2.5), (2.5, 5.0), (5.0, 7.5), (7.5, 10.0)]


def test_invalid_values_and_k():
    with pytest.raises(ValueError):
        quantile_bins([], 1)
    for bad in ([1, "2"], [True, 2], "12", None):
        with pytest.raises(TypeError):
            quantile_bins(bad, 1)
    for k in (0, -1, True, 1.0):
        with pytest.raises(ValueError):
            quantile_bins([1, 2, 3], k)
    with pytest.raises(ValueError):
        quantile_bins([1, 1, 2], 3)


def test_assign_boundaries():
    bins = [(0.0, 1.0), (1.0, 2.0), (2.0, 3.0)]
    assert assign([0, 0.5, 1, 1.999, 2, 3], bins) == [0, 0, 1, 1, 2, 2]
    for bad in (-0.1, 3.1):
        with pytest.raises(ValueError):
            assign([bad], bins)
    assert assign([], bins) == []


def test_assign_rejects_bad_bins():
    for bins in ([], [(0.0, 1.0), (2.0, 3.0)], [(1.0, 0.0)], [(0.0, 2.0), (2.0, 1.0)], [(0.0,)]):
        with pytest.raises(ValueError):
            assign([0.5], bins)


def test_counts_differ_by_at_most_one_on_random_data():
    rng = random.Random(7)
    values = [rng.random() for _ in range(1000)]
    for k in (3, 7, 10):
        bins = quantile_bins(values, k)
        counts = [0] * k
        for index in assign(values, bins):
            counts[index] += 1
        assert sum(counts) == 1000
        assert max(counts) - min(counts) <= 1


def test_repeated_values_collapse_bins():
    bins = quantile_bins([1, 1, 1, 1, 2, 2, 3, 3], 2)
    assert bins == [(1.0, 1.5), (1.5, 3.0)]
    assert assign([1, 2, 3], bins) == [0, 1, 1]


def test_negative_and_mixed_types():
    bins = quantile_bins([-4, -2, 0, 2.5, 4], 2)
    assert bins == [(-4.0, 0.0), (0.0, 4.0)]
    assert assign([-4, -0.0, 4], bins) == [0, 1, 1]


def test_interpolation_in_the_last_interval():
    assert quantile_bins([1, 2, 3, 4], 4) == [(1.0, 1.75), (1.75, 2.5), (2.5, 3.25), (3.25, 4.0)]


def test_assign_requires_contiguous_bins():
    assert assign([1.5], [(0.0, 1.0), (1.0, 2.0)]) == [1]
    with pytest.raises(ValueError):
        assign([0.5], [(0.0, 1.0), (1.5, 2.0)])
    with pytest.raises(ValueError):
        assign([0.5], [(0.0, 1.0), (0.5, 2.0)])


def test_non_finite_values_are_rejected():
    bins = [(0.0, 1.0)]
    for bad in (float("nan"), float("inf"), float("-inf")):
        with pytest.raises(ValueError):
            assign([0.5, bad], bins)
        with pytest.raises(ValueError):
            quantile_bins([0, bad, 1], 1)
```
