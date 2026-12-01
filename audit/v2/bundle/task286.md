# task286: Spearman Rank Correlation

## Description

Implement rank_average(values: list[float]) -> list[float] and spearman(x: list[float], y: list[float]) -> float. rank_average assigns ranks starting at 1 for the smallest value, giving tied values the mean of the positions they occupy. spearman ranks both lists with rank_average and returns the Pearson correlation of the two rank lists, computed as the covariance of the ranks divided by the product of their standard deviations, rounded to 12 decimals; it must not use the shortcut formula 1 - 6 * sum(d**2) / (n * (n**2 - 1)), which is wrong when ties exist. spearman raises ValueError for lists of different length, fewer than 2 elements, a NaN value, or a list whose values are all equal (zero variance). rank_average accepts any length, including an empty list, and all-equal values, and raises ValueError only for a NaN value. A value that is not an int or float (bool included) raises TypeError. Example: spearman([1, 2, 3, 4, 5], [5, 6, 7, 8, 7]) == 0.8207826816681233 (within 1e-9), spearman([1, 2, 3], [3, 2, 1]) == -1.0, and rank_average([10, 20, 20, 30]) == [1.0, 2.5, 2.5, 4.0].

## Reference solution (src/solution.py)

```python
import math


def _check(values) -> None:
    for v in values:
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise TypeError("values must be int or float")
        if isinstance(v, float) and math.isnan(v):
            raise ValueError("NaN is not allowed")


def rank_average(values: list) -> list:
    _check(values)
    n = len(values)
    order = sorted(range(n), key=lambda i: values[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and values[order[j + 1]] == values[order[i]]:
            j += 1
        avg = (i + 1 + j + 1) / 2
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def spearman(x: list, y: list) -> float:
    if len(x) != len(y):
        raise ValueError("x and y must have the same length")
    if len(x) < 2:
        raise ValueError("at least two pairs are required")
    rx, ry = rank_average(x), rank_average(y)
    n = len(rx)
    mx, my = sum(rx) / n, sum(ry) / n
    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    vx = sum((a - mx) ** 2 for a in rx)
    vy = sum((b - my) ** 2 for b in ry)
    if vx == 0 or vy == 0:
        raise ValueError("a constant list has no rank correlation")
    return round(cov / math.sqrt(vx * vy), 12)
```

## Full test suite (tests/test_solution.py)

```python
import math

import pytest

from src.solution import rank_average, spearman


def test_worked_examples():
    assert spearman([1, 2, 3, 4, 5], [5, 6, 7, 8, 7]) == pytest.approx(0.8207826816681233, abs=1e-9)
    assert spearman([1, 2, 3], [3, 2, 1]) == -1.0
    assert rank_average([10, 20, 20, 30]) == [1.0, 2.5, 2.5, 4.0]


def test_perfect_positive_correlation():
    assert spearman([1, 2, 3, 4], [10, 20, 30, 40]) == 1.0
    assert spearman([1, 2, 3, 4], [1, 4, 9, 16]) == 1.0


def test_length_mismatch_raises_value_error():
    with pytest.raises(ValueError):
        spearman([1, 2, 3], [1, 2])


def test_ties_are_not_the_shortcut_formula():
    x = [1, 2, 2, 3]
    y = [1, 2, 3, 3]
    shortcut = 1 - 6 * sum((a - b) ** 2 for a, b in zip(rank_average(x), rank_average(y))) / (4 * 15)
    assert spearman(x, y) != pytest.approx(shortcut)
    rx, ry = rank_average(x), rank_average(y)
    mx, my = sum(rx) / 4, sum(ry) / 4
    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    pearson = cov / math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    assert spearman(x, y) == pytest.approx(pearson, abs=1e-9)
    assert spearman(x, y) == pytest.approx(0.833333333333, abs=1e-9)


def test_two_elements_minimum():
    assert spearman([1, 2], [2, 1]) == -1.0
    with pytest.raises(ValueError):
        spearman([1], [2])


def test_constant_list_raises_value_error():
    with pytest.raises(ValueError):
        spearman([1, 1, 1], [1, 2, 3])
    with pytest.raises(ValueError):
        spearman([1, 2, 3], [7, 7, 7])


def test_rank_average_all_tied_and_single():
    assert rank_average([5, 5, 5]) == [2.0, 2.0, 2.0]
    assert rank_average([9]) == [1.0]
    assert rank_average([]) == []


def test_nan_and_bool_rejected():
    with pytest.raises(ValueError):
        spearman([1, math.nan, 3], [1, 2, 3])
    with pytest.raises(TypeError):
        rank_average([1, True])
    with pytest.raises(TypeError):
        rank_average(["a"])


def test_symmetric_and_bounded():
    x = [3, 1, 4, 1, 5, 9, 2, 6]
    y = [2, 7, 1, 8, 2, 8, 1, 8]
    r = spearman(x, y)
    assert r == spearman(y, x)
    assert -1.0 <= r <= 1.0


def test_result_is_rounded_to_12_decimals():
    r = spearman([1, 2, 3, 4, 5, 6], [1, 3, 2, 6, 5, 4])
    assert r == round(r, 12)
    assert r == pytest.approx(0.714285714286, abs=1e-9)


def test_rank_average_handles_unsorted_input_order():
    assert rank_average([30, 10, 20, 10]) == [4.0, 1.5, 3.0, 1.5]


def test_float_values_are_ranked_and_only_nan_is_rejected():
    assert rank_average([1.5, 0.5, 2.5]) == [2.0, 1.0, 3.0]
    assert spearman([1.0, 2.0, 3.0], [10.0, 20.0, 30.0]) == 1.0
    with pytest.raises(ValueError):
        rank_average([1.0, float("nan")])


def test_rank_average_accepts_short_and_constant_lists_while_spearman_rejects_them():
    assert rank_average([7, 7]) == [1.5, 1.5]
    assert rank_average([]) == []
    with pytest.raises(ValueError):
        spearman([7, 7], [1, 2])
```
