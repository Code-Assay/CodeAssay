import pytest

from src.solution import integrate, time_weighted_average

SAMPLES = [(0, 1.0), (10, 3.0), (20, 2.0)]


def test_window_inside_one_step():
    assert integrate(SAMPLES, 12, 18) == 18.0
    assert time_weighted_average(SAMPLES, 12, 18) == 3.0
    assert time_weighted_average(SAMPLES, 25, 100) == 2.0


def test_window_ending_exactly_at_a_sample():
    assert integrate(SAMPLES, 0, 10) == 10.0
    assert integrate(SAMPLES, 0, 20) == 40.0


def test_errors_on_window_and_coverage():
    with pytest.raises(ValueError):
        integrate(SAMPLES, 5, 5)
    with pytest.raises(ValueError):
        integrate(SAMPLES, 6, 5)
    with pytest.raises(ValueError):
        integrate(SAMPLES, -1, 5)
    with pytest.raises(ValueError):
        integrate([], 0, 5)


def test_type_errors():
    for bad in ("x", [(0, "1")], [(True, 1)], [(0, 1, 2)], [[0, 1]]):
        with pytest.raises(TypeError):
            integrate(bad, 0, 1)
    with pytest.raises(TypeError):
        integrate(SAMPLES, "0", 1)


def test_many_steps_hand_computed():
    samples = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)]
    assert integrate(samples, 0.5, 3.5) == pytest.approx(0.5 * 1 + 2 + 3 + 0.5 * 4)
    assert time_weighted_average(samples, 0, 5) == 3.0


def test_non_finite_timestamps_and_window_are_rejected():
    nan, inf = float("nan"), float("inf")
    with pytest.raises(ValueError):
        integrate([(nan, 1.0), (1, 2.0)], 0, 10)
    with pytest.raises(ValueError):
        integrate([(0, 1.0), (nan, 2.0), (5, 3.0)], 0, 10)
    with pytest.raises(ValueError):
        integrate([(0, 1.0)], nan, 10)
    with pytest.raises(ValueError):
        time_weighted_average([(0, 1.0)], 0, inf)
