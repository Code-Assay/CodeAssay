from fractions import Fraction

import pytest

from src.solution import best_split, cusum, detect_shift


def test_rule02_values_that_are_not_a_list_raise_type_error():
    """Rule 2: values must be a list [...] TypeError otherwise"""
    with pytest.raises(TypeError):
        cusum((0, 0, 5, 5), threshold=3)
    with pytest.raises(TypeError):
        best_split((1, 1, 9, 9))
    with pytest.raises(TypeError):
        detect_shift((1, 1, 9, 9))


def test_rule03_elements_that_are_not_int_or_float_raise_type_error():
    """Rule 3: of int or float [...] TypeError otherwise"""
    with pytest.raises(TypeError):
        cusum([1, "5", 2], threshold=1)
    with pytest.raises(TypeError):
        cusum([Fraction(1, 2), Fraction(3, 2), Fraction(1, 2)], threshold=1)
    with pytest.raises(TypeError):
        best_split([Fraction(1), Fraction(1), Fraction(9), Fraction(9)])
    with pytest.raises(TypeError):
        detect_shift([Fraction(1), Fraction(1), Fraction(9), Fraction(9)])


def test_rule04_bool_elements_raise_type_error():
    """Rule 4: bool excluded; TypeError otherwise"""
    with pytest.raises(TypeError):
        cusum([True, False, True], threshold=1)
    with pytest.raises(TypeError):
        best_split([1, 2, True, 4])
    with pytest.raises(TypeError):
        detect_shift([0, 0, True, True])


def test_rule05_target_none_means_the_mean_of_the_values():
    """Rule 5: the target is the mean of values when None"""
    assert cusum([4, 4, 4, 4], threshold=1) == []
    assert cusum([1, 1, 1, 9], threshold=5) == [2, 3]
    assert cusum([1, 1, 1, 9], threshold=5, target=None) == [2, 3]


def test_rule08_statistics_do_not_go_below_zero():
    """Rule 8: max(0, s_pos [...] max(0, s_neg"""
    assert cusum([-4, 3, 3], threshold=5, target=0) == [2]
    assert cusum([4, -3, -3], threshold=5, target=0) == [2]


def test_rule12_parameter_that_is_not_a_number_raises_value_error():
    """Rule 12: threshold must be a finite positive number, drift a finite number >= 0, and target a finite number or None (ValueError"""
    with pytest.raises(ValueError):
        cusum([1, 2, 3], threshold="3")
    with pytest.raises(ValueError):
        cusum([1, 2, 3], threshold=2, drift="0")
    with pytest.raises(ValueError):
        cusum([1, 2, 3], threshold=2, target="2")


def test_rule13_threshold_that_is_not_positive_raises_value_error():
    """Rule 13: threshold must be a finite positive number [...] (ValueError"""
    for threshold in (0, 0.0, -2.5):
        with pytest.raises(ValueError):
            cusum([3.0, 4.0, 5.0], threshold=threshold)


def test_rule14_negative_drift_raises_value_error():
    """Rule 14: drift a finite number >= 0 [...] (ValueError"""
    for drift in (-1, -0.25):
        with pytest.raises(ValueError):
            cusum([3.0, 4.0, 5.0], threshold=2, drift=drift)


def test_rule17_empty_list_gives_empty_list():
    """Rule 17: An empty list gives []"""
    assert cusum([], threshold=3) == []
    assert cusum([], threshold=0.5, drift=2) == []


def test_rule22_tie_goes_to_the_smallest_k():
    """Rule 22: ties go to the smallest k"""
    assert best_split([5, 5, 1, 1, 5, 5])[0] == 2
    assert best_split([7, 7, 7, 7, 7, 7])[0] == 2


def test_rule26_error_of_exactly_half_still_returns_k():
    """Rule 26: returns k when the minimal two-segment error is at most half of the single-segment error"""
    assert detect_shift([1, 3, 5, 3]) == 2
    assert detect_shift([2, 6, 10, 6]) == 2
