# task414: Change Point Detection by Cumulative Sum

## Description

Implement cusum(values: list[float], threshold: float, drift: float = 0.0, target: float | None = None) -> list[int], best_split(values: list[float]) -> tuple[int, float], and detect_shift(values: list[float]) -> int | None. values must be a list of int or float (bool excluded; TypeError otherwise). cusum runs the two-sided CUSUM test: the target is the mean of values when None; walking the values in order it keeps s_pos = max(0, s_pos + (x - target) - drift) and s_neg = max(0, s_neg - (x - target) - drift), and when either statistic exceeds threshold at index i, i is appended to the result and both statistics are reset to 0. threshold must be a finite positive number, drift a finite number >= 0, and target a finite number or None (ValueError; NaN and infinity are rejected). An empty list gives []. best_split(values: list[float]) -> tuple[int, float] returns the split index k with 2 <= k <= n - 2 that minimizes the two-segment squared error, that is the sum over the first k values of (x - mean of first k) ** 2 plus the same sum over the remaining values, together with that minimal error; ties go to the smallest k, and fewer than 4 values raise ValueError. detect_shift returns None for fewer than 4 values or when the single-segment squared error (the same sum over all values around their overall mean) is 0; otherwise it calls best_split and returns k when the minimal two-segment error is at most half of the single-segment error, and None otherwise. Example: cusum([0, 0, 0, 5, 5, 5], threshold=8, target=0) == [4] (the statistic is 5 at index 3, 10 at index 4 where it is reset, and 5 at index 5) best_split([1, 1, 1, 1, 9, 9, 9, 9]) == (4, 0.0), detect_shift([1, 1, 1, 1, 9, 9, 9, 9]) == 4, and detect_shift([1, 2, 1, 2, 1, 2]) is None.

## Reference solution (src/solution.py)

```python
import math


def _check_values(values) -> None:
    if not isinstance(values, list) or any(
        isinstance(v, bool) or not isinstance(v, (int, float)) for v in values
    ):
        raise TypeError("values must be a list of numbers")


def _number(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def cusum(values: list, threshold: float, drift: float = 0.0, target=None) -> list:
    _check_values(values)
    if not _number(threshold) or not math.isfinite(threshold) or threshold <= 0:
        raise ValueError("threshold must be a finite positive number")
    if not _number(drift) or not math.isfinite(drift) or drift < 0:
        raise ValueError("drift must be a finite number >= 0")
    if not values:
        return []
    if target is None:
        target = sum(values) / len(values)
    elif not _number(target) or not math.isfinite(target):
        raise ValueError("target must be a finite number or None")
    s_pos = s_neg = 0.0
    detections = []
    for index, x in enumerate(values):
        deviation = x - target
        s_pos = max(0.0, s_pos + deviation - drift)
        s_neg = max(0.0, s_neg - deviation - drift)
        if s_pos > threshold or s_neg > threshold:
            detections.append(index)
            s_pos = s_neg = 0.0
    return detections


def _sse(segment: list) -> float:
    mean = sum(segment) / len(segment)
    return sum((x - mean) ** 2 for x in segment)


def best_split(values: list) -> tuple:
    _check_values(values)
    n = len(values)
    if n < 4:
        raise ValueError("best_split needs at least four values")
    best_k = None
    best_error = None
    for k in range(2, n - 1):
        error = _sse(values[:k]) + _sse(values[k:])
        if best_error is None or error < best_error:
            best_error = error
            best_k = k
    return best_k, best_error


def detect_shift(values: list):
    _check_values(values)
    if len(values) < 4:
        return None
    total = _sse(values)
    if total == 0:
        return None
    k, error = best_split(values)
    return k if error <= total / 2 else None
```

## Full test suite (tests/test_solution.py)

```python
import random

import pytest

from src.solution import best_split, cusum, detect_shift


def test_worked_examples():
    assert cusum([0, 0, 0, 5, 5, 5], threshold=8, target=0) == [4]
    assert cusum([0, 0, 0, 5, 5, 5], threshold=4, target=0) == [3, 4, 5]
    assert best_split([1, 1, 1, 1, 9, 9, 9, 9]) == (4, 0.0)
    assert detect_shift([1, 1, 1, 1, 9, 9, 9, 9]) == 4
    assert detect_shift([1, 2, 1, 2, 1, 2]) is None


def test_cusum_negative_shift_and_reset():
    values = [0, 0, -3, -3, 0, 0, -3, -3]
    assert cusum(values, threshold=4, target=0) == [3, 7]


def test_cusum_drift_suppresses_small_deviations():
    values = [1, 1, 1, 1, 1, 1]
    assert cusum(values, threshold=2, target=0) == [2, 5]
    assert cusum(values, threshold=2, drift=1, target=0) == []
    assert cusum(values, threshold=2, drift=0.5, target=0) == [4]


def test_cusum_default_target_is_the_mean():
    values = [0, 0, 0, 0, 10, 10, 10, 10]
    assert cusum(values, threshold=12) == [2, 6]
    assert cusum(values, threshold=12, target=5) == [2, 6]
    assert cusum(values, threshold=12, target=0) == [5, 7]


def test_cusum_threshold_is_strict():
    assert cusum([2, 2], threshold=4, target=0) == []
    assert cusum([2, 2, 1], threshold=4, target=0) == [2]


def test_cusum_validation_and_empty():
    assert cusum([], threshold=1) == []
    for bad in (0, -1, "1", None):
        with pytest.raises(ValueError):
            cusum([1, 2], threshold=bad)
    with pytest.raises(ValueError):
        cusum([1, 2], threshold=1, drift=-0.1)
    with pytest.raises(ValueError):
        cusum([1, 2], threshold=1, target="0")
    for bad in ([1, "2"], [True], "12", None):
        with pytest.raises(TypeError):
            cusum(bad, threshold=1)
        with pytest.raises(TypeError):
            detect_shift(bad)
        with pytest.raises(TypeError):
            best_split(bad)


def test_detect_shift_short_and_constant_inputs():
    assert detect_shift([]) is None
    assert detect_shift([5]) is None
    assert detect_shift([1, 9, 9]) is None
    assert detect_shift([3, 3, 3, 3]) is None
    assert detect_shift([0, 0, 9, 9]) == 2
    for short in ([], [1], [1, 2, 3]):
        with pytest.raises(ValueError):
            best_split(short)


def test_best_split_ties_pick_smallest_k():
    assert best_split([0, 0, 10, 10, 0, 0]) == (2, 100.0)
    assert best_split([1, 1, 1, 1]) == (2, 0.0)


def test_best_split_error_is_hand_computed():
    k, error = best_split([1, 3, 10, 12, 14])
    assert k == 2
    assert error == pytest.approx(2.0 + 8.0)


def test_detect_shift_downward_step_with_noise():
    rng = random.Random(1)
    values = [10 + rng.uniform(-0.5, 0.5) for _ in range(30)] + [2 + rng.uniform(-0.5, 0.5) for _ in range(20)]
    assert detect_shift(values) == 30


def test_detect_shift_returns_none_for_alternating_data_or_one_outlier():
    assert detect_shift([0, 1, 0, 1, 0, 1, 0, 1]) is None
    assert detect_shift([5, 5, 5, 5, 5, 6]) is None
    assert detect_shift([0, 0, 10, 10, 0, 0]) is None


def test_detect_shift_threshold_is_half_of_total_error():
    # two segments with within-segment spread; the split removes most of the error
    values = [0, 2, 0, 2, 0, 2, 4, 6, 4, 6, 4, 6]
    assert detect_shift(values) == 6
    # a split that removes exactly half of the error still counts
    assert detect_shift([0, 0, 2, 2, 0, 0, 2, 2, 5, 5, 7, 7, 5, 5, 7, 7]) == 8


def test_negative_side_statistic_floor_drift_and_strict_threshold():
    assert cusum([0, 0, 0], threshold=0.5, target=0) == []
    assert cusum([0, 0, -3, -3], threshold=4, drift=1, target=0) == []
    assert cusum([0, -2, -2], threshold=4, target=0) == []
    assert cusum([0, -2, -2, -1], threshold=4, target=0) == [3]


def test_detect_shift_boundary_of_the_half_rule():
    # the best split of [0, 0, 0, 1, 0, 1] leaves exactly half of the total error
    assert best_split([0, 0, 0, 1, 0, 1]) == (3, pytest.approx(2 / 3))
    assert detect_shift([0, 0, 0, 1, 0, 1]) == 3
    # the best split of [0, 0, 0, 0, 1, 4] leaves 27/77 of the total error
    assert detect_shift([0, 0, 0, 0, 1, 4]) == 4


def test_non_finite_parameters_are_rejected():
    nan, inf = float("nan"), float("inf")
    for bad in (nan, inf):
        with pytest.raises(ValueError):
            cusum([1, 2], threshold=bad)
        with pytest.raises(ValueError):
            cusum([1, 2], threshold=1, drift=bad)
        with pytest.raises(ValueError):
            cusum([1, 2], threshold=1, target=bad)
```
