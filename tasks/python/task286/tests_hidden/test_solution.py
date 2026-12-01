import math

import pytest

from src.solution import rank_average, spearman


def test_worked_examples():
    assert spearman([1, 2, 3, 4, 5], [5, 6, 7, 8, 7]) == pytest.approx(0.8207826816681233, abs=1e-9)
    assert spearman([1, 2, 3], [3, 2, 1]) == -1.0
    assert rank_average([10, 20, 20, 30]) == [1.0, 2.5, 2.5, 4.0]


def test_length_mismatch_raises_value_error():
    with pytest.raises(ValueError):
        spearman([1, 2, 3], [1, 2])


def test_two_elements_minimum():
    assert spearman([1, 2], [2, 1]) == -1.0
    with pytest.raises(ValueError):
        spearman([1], [2])


def test_rank_average_all_tied_and_single():
    assert rank_average([5, 5, 5]) == [2.0, 2.0, 2.0]
    assert rank_average([9]) == [1.0]
    assert rank_average([]) == []


def test_symmetric_and_bounded():
    x = [3, 1, 4, 1, 5, 9, 2, 6]
    y = [2, 7, 1, 8, 2, 8, 1, 8]
    r = spearman(x, y)
    assert r == spearman(y, x)
    assert -1.0 <= r <= 1.0


def test_rank_average_handles_unsorted_input_order():
    assert rank_average([30, 10, 20, 10]) == [4.0, 1.5, 3.0, 1.5]


def test_rank_average_accepts_short_and_constant_lists_while_spearman_rejects_them():
    assert rank_average([7, 7]) == [1.5, 1.5]
    assert rank_average([]) == []
    with pytest.raises(ValueError):
        spearman([7, 7], [1, 2])
