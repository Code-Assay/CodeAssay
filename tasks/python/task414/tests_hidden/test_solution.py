import random

import pytest

from src.solution import best_split, cusum, detect_shift


def test_worked_examples():
    assert cusum([0, 0, 0, 5, 5, 5], threshold=8, target=0) == [4]
    assert cusum([0, 0, 0, 5, 5, 5], threshold=4, target=0) == [3, 4, 5]
    assert best_split([1, 1, 1, 1, 9, 9, 9, 9]) == (4, 0.0)
    assert detect_shift([1, 1, 1, 1, 9, 9, 9, 9]) == 4
    assert detect_shift([1, 2, 1, 2, 1, 2]) is None


def test_cusum_drift_suppresses_small_deviations():
    values = [1, 1, 1, 1, 1, 1]
    assert cusum(values, threshold=2, target=0) == [2, 5]
    assert cusum(values, threshold=2, drift=1, target=0) == []
    assert cusum(values, threshold=2, drift=0.5, target=0) == [4]


def test_cusum_threshold_is_strict():
    assert cusum([2, 2], threshold=4, target=0) == []
    assert cusum([2, 2, 1], threshold=4, target=0) == [2]


def test_detect_shift_short_and_constant_inputs():
    assert detect_shift([]) is None
    assert detect_shift([5]) is None
    assert detect_shift([1, 9, 9]) is None
    assert detect_shift([3, 3, 3, 3]) is None
    assert detect_shift([0, 0, 9, 9]) == 2
    for short in ([], [1], [1, 2, 3]):
        with pytest.raises(ValueError):
            best_split(short)


def test_best_split_error_is_hand_computed():
    k, error = best_split([1, 3, 10, 12, 14])
    assert k == 2
    assert error == pytest.approx(2.0 + 8.0)


def test_detect_shift_returns_none_for_alternating_data_or_one_outlier():
    assert detect_shift([0, 1, 0, 1, 0, 1, 0, 1]) is None
    assert detect_shift([5, 5, 5, 5, 5, 6]) is None
    assert detect_shift([0, 0, 10, 10, 0, 0]) is None


def test_negative_side_statistic_floor_drift_and_strict_threshold():
    assert cusum([0, 0, 0], threshold=0.5, target=0) == []
    assert cusum([0, 0, -3, -3], threshold=4, drift=1, target=0) == []
    assert cusum([0, -2, -2], threshold=4, target=0) == []
    assert cusum([0, -2, -2, -1], threshold=4, target=0) == [3]


def test_non_finite_parameters_are_rejected():
    nan, inf = float("nan"), float("inf")
    for bad in (nan, inf):
        with pytest.raises(ValueError):
            cusum([1, 2], threshold=bad)
        with pytest.raises(ValueError):
            cusum([1, 2], threshold=1, drift=bad)
        with pytest.raises(ValueError):
            cusum([1, 2], threshold=1, target=bad)
