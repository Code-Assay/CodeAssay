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
