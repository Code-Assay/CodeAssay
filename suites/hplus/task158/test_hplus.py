import pytest

from src.solution import linear_regression


def test_rule05_values_are_rounded_to_six_decimal_places():
    """Rule 5: rounded to 6 decimal places using Python's built-in round"""
    # slope 12/19 = 0.63157894..., intercept 1/19 = 0.05263157...
    slope, intercept = linear_regression([2, 5, 7], [1, 4, 4])
    assert slope == 0.631579
    assert intercept == 0.052632
    # slope 31/42 = 0.73809523..., intercept -13/42 = -0.30952380...
    slope, intercept = linear_regression([3, 4, 6, 9], [2, 2, 5, 6])
    assert slope == 0.738095
    assert intercept == -0.309524
    # slope -5/7 = -0.71428571..., intercept 24/7 = 3.42857142...
    slope, intercept = linear_regression([-2, 0, 1], [5, 3, 3])
    assert slope == -0.714286
    assert intercept == 3.428571


def test_rule07_fewer_than_two_points_raise_value_error():
    """Rule 7: or if there are fewer than 2 points"""
    with pytest.raises(ValueError):
        linear_regression([], [])
    with pytest.raises(ValueError):
        linear_regression([4.0], [9.0])
