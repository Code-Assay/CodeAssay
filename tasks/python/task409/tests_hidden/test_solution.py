import pytest

from src.solution import integrate, time_weighted_average

SAMPLES = [(0, 1.0), (10, 3.0), (20, 2.0)]


def test_worked_examples():
    assert integrate(SAMPLES, 0, 30) == 60.0
    assert time_weighted_average(SAMPLES, 0, 30) == 2.0
    assert time_weighted_average(SAMPLES, 5, 15) == 2.0


def test_window_starting_exactly_at_a_sample():
    assert time_weighted_average(SAMPLES, 10, 20) == 3.0
    assert time_weighted_average(SAMPLES, 20, 21) == 2.0
    assert integrate(SAMPLES, 10, 30) == 50.0


def test_single_sample_and_return_type():
    result = time_weighted_average([(0, 4)], 3, 7)
    assert result == 4.0 and isinstance(result, float)
    assert isinstance(integrate([(0, 4)], 0, 1), float)


def test_unsorted_or_duplicate_timestamps():
    with pytest.raises(ValueError):
        integrate([(0, 1), (10, 2), (10, 3)], 0, 20)
    with pytest.raises(ValueError):
        integrate([(5, 1), (0, 2)], 0, 20)


def test_negative_values_and_fractional_times():
    samples = [(0.0, -2.0), (0.5, 4.0)]
    assert integrate(samples, 0, 1) == pytest.approx(-1.0 + 2.0)
    assert time_weighted_average(samples, 0.25, 0.75) == pytest.approx(1.0)


def test_two_unsorted_samples_are_rejected_even_when_start_matches_the_first():
    with pytest.raises(ValueError):
        integrate([(5, 1), (0, 2)], 5, 10)
