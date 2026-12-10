import pytest

from src.solution import integrate, time_weighted_average


def test_rule05_samples_that_are_not_a_list_raise_type_error():
    """Rule 5: a non-list samples [...] raises TypeError"""
    for bad in (((0, 1.0), (10, 3.0)), None):
        with pytest.raises(TypeError):
            integrate(bad, 0, 5)
    with pytest.raises(TypeError):
        time_weighted_average(((0, 2.0),), 1, 3)


def test_rule06_pair_entry_that_is_not_a_number_raises_type_error():
    """Rule 6: or a pair whose entries are not int or float raises TypeError"""
    for bad in ([(0, 1.0), (4, "2.0")], [(0, None)], [("0", 1.0)]):
        with pytest.raises(TypeError):
            integrate(bad, 0, 3)


def test_rule07_bool_entries_of_a_pair_raise_type_error():
    """Rule 7: bool excluded"""
    for bad in ([(0, True)], [(False, 2.0)], [(0, 1.0), (1, False)]):
        with pytest.raises(TypeError):
            integrate(bad, 0, 2)


def test_rule08_non_finite_timestamp_raises_value_error():
    """Rule 8: Timestamps [...] must be finite; NaN or infinity raises ValueError"""
    nan, inf = float("nan"), float("inf")
    for bad in ([(0, 1.0), (inf, 2.0)], [(-inf, 1.0), (0, 2.0)], [(0, 1.0), (5, 2.0), (nan, 3.0)]):
        with pytest.raises(ValueError):
            integrate(bad, 1, 4)


def test_rule09_non_finite_start_raises_value_error():
    """Rule 9: start [...] must be finite; NaN or infinity raises ValueError"""
    nan, inf = float("nan"), float("inf")
    with pytest.raises(ValueError):
        integrate([(0, 2.0), (4, 1.0)], nan, 6)
    with pytest.raises(ValueError):
        time_weighted_average([(1, 5.0)], nan, 3)
    with pytest.raises(ValueError):
        integrate([(0, 2.0), (4, 1.0)], inf, 6)


def test_rule10_non_finite_end_raises_value_error():
    """Rule 10: and end must be finite; NaN or infinity raises ValueError"""
    nan, inf = float("nan"), float("inf")
    with pytest.raises(ValueError):
        integrate([(0, 2.0), (4, 1.0)], 1, inf)
    with pytest.raises(ValueError):
        integrate([(0, 2.0), (4, 1.0)], 1, nan)
    with pytest.raises(ValueError):
        time_weighted_average([(1, 5.0)], 2, nan)


def test_rule12_no_sample_at_or_before_start_raises_value_error():
    """Rule 12: ValueError is raised when no sample is at or before start"""
    with pytest.raises(ValueError):
        integrate([(3, 1.0), (8, 2.0)], 2, 9)
    with pytest.raises(ValueError):
        time_weighted_average([(0.5, 4.0)], 0.25, 1)
    with pytest.raises(ValueError):
        integrate([], 1, 2)


def test_rule13_end_not_after_start_raises_value_error():
    """Rule 13: or when end <= start"""
    samples = [(0, 2.0), (4, 1.0)]
    with pytest.raises(ValueError):
        integrate(samples, 3, 3)
    with pytest.raises(ValueError):
        integrate(samples, 7, 2)
    with pytest.raises(ValueError):
        time_weighted_average(samples, 4, 1)
