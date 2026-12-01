import random

import pytest

from src.solution import best_split, cusum, detect_shift


def test_cusum_negative_shift_and_reset():
    values = [0, 0, -3, -3, 0, 0, -3, -3]
    assert cusum(values, threshold=4, target=0) == [3, 7]


def test_cusum_default_target_is_the_mean():
    values = [0, 0, 0, 0, 10, 10, 10, 10]
    assert cusum(values, threshold=12) == [2, 6]
    assert cusum(values, threshold=12, target=5) == [2, 6]
    assert cusum(values, threshold=12, target=0) == [5, 7]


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


def test_best_split_ties_pick_smallest_k():
    assert best_split([0, 0, 10, 10, 0, 0]) == (2, 100.0)
    assert best_split([1, 1, 1, 1]) == (2, 0.0)


def test_detect_shift_downward_step_with_noise():
    rng = random.Random(1)
    values = [10 + rng.uniform(-0.5, 0.5) for _ in range(30)] + [2 + rng.uniform(-0.5, 0.5) for _ in range(20)]
    assert detect_shift(values) == 30


def test_detect_shift_threshold_is_half_of_total_error():
    # two segments with within-segment spread; the split removes most of the error
    values = [0, 2, 0, 2, 0, 2, 4, 6, 4, 6, 4, 6]
    assert detect_shift(values) == 6
    # a split that removes exactly half of the error still counts
    assert detect_shift([0, 0, 2, 2, 0, 0, 2, 2, 5, 5, 7, 7, 5, 5, 7, 7]) == 8


def test_detect_shift_boundary_of_the_half_rule():
    # the best split of [0, 0, 0, 1, 0, 1] leaves exactly half of the total error
    assert best_split([0, 0, 0, 1, 0, 1]) == (3, pytest.approx(2 / 3))
    assert detect_shift([0, 0, 0, 1, 0, 1]) == 3
    # the best split of [0, 0, 0, 0, 1, 4] leaves 27/77 of the total error
    assert detect_shift([0, 0, 0, 0, 1, 4]) == 4
