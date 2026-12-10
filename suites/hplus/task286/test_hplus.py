import pytest

from src.solution import rank_average, spearman


def test_rule08_result_has_12_decimals():
    """Rule 8: rounded to 12 decimals"""
    # exact value 25/28 = 0.892857142857142857...
    assert spearman([1, 2, 3, 4, 5, 6, 7], [2, 1, 4, 3, 6, 5, 7]) == 0.892857142857
    # with ties, exact value 0.763157894736842105...
    assert spearman([1, 2, 2, 3, 5], [2, 1, 3, 3, 4]) == 0.763157894737


def test_rule10_fewer_than_two_elements_raise_value_error():
    """Rule 10: spearman raises ValueError for [...] fewer than 2 elements"""
    with pytest.raises(ValueError):
        spearman([], [])
    with pytest.raises(ValueError):
        spearman([4.5], [9])


def test_rule11_spearman_raises_value_error_for_nan():
    """Rule 11: spearman raises ValueError for [...] a NaN value"""
    nan = float("nan")
    with pytest.raises(ValueError):
        spearman([1.0, nan, 3.0, 2.0], [4, 3, 2, 1])
    with pytest.raises(ValueError):
        spearman([4, 3, 2, 1], [0.5, 2.5, nan, 1.5])


def test_rule15_rank_average_raises_value_error_for_nan():
    """Rule 15: and raises ValueError only for a NaN value"""
    nan = float("nan")
    with pytest.raises(ValueError):
        rank_average([nan])
    with pytest.raises(ValueError):
        rank_average([2, nan, 1.5, 3])


def test_rule16_value_that_is_no_number_raises_type_error():
    """Rule 16: A value that is not an int or float [...] raises TypeError"""
    with pytest.raises(TypeError):
        rank_average(["1", "2"])
    with pytest.raises(TypeError):
        rank_average([3, None, 1])
    with pytest.raises(TypeError):
        spearman([1, 2, "3"], [1, 2, 3])
    with pytest.raises(TypeError):
        spearman([1, 2, 3], ["x", "y", "z"])
