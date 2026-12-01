import pytest

from src.solution import Interpolator


def test_worked_examples():
    f = Interpolator([(0, 0), (10, 100), (20, 0)])
    assert f(5) == 50.0 and f(10) == 100.0 and f(15) == 50.0
    with pytest.raises(ValueError):
        f(25)
    assert Interpolator([(0, 0), (10, 100), (20, 0)], extrapolate=True)(25) == -50.0
    assert Interpolator([(0, 0), (10, 100)]).inverse(25) == 2.5


def test_construction_errors():
    with pytest.raises(ValueError):
        Interpolator([(0, 0), (0, 1)])
    with pytest.raises(ValueError):
        Interpolator([(0, 0), (5, 1), (0, 2)])
    for bad in ([(0, 0)], [], [(0, 0), (1, "1")], [(0, 0), [1, 1]], [(0, 0), (True, 1)], "ab"):
        with pytest.raises(TypeError):
            Interpolator(bad)


def test_extrapolation_on_both_ends():
    f = Interpolator([(0, 0), (1, 2), (3, 2)], extrapolate=True)
    assert f(-1) == -2.0
    assert f(10) == 2.0
    g = Interpolator([(0, 0), (1, 2), (3, 2)])
    with pytest.raises(ValueError):
        g(-0.001)
    with pytest.raises(ValueError):
        g(3.001)


def test_inverse_requires_strict_monotonic_y():
    for points in ([(0, 0), (1, 1), (2, 0)], [(0, 1), (1, 1)], [(0, 3), (1, 1), (2, 1)]):
        with pytest.raises(ValueError):
            Interpolator(points).inverse(0.5)


def test_fractional_and_negative_coordinates():
    f = Interpolator([(-1.5, -3), (0.5, 1), (2.5, 0)])
    assert f(-0.5) == pytest.approx(-1.0)
    assert f(1.5) == pytest.approx(0.5)
    assert f(0.5) == 1.0


def test_duplicate_detection_compares_x_values_only():
    with pytest.raises(ValueError):
        Interpolator([(1, 5), (1, 6)])
    f = Interpolator([(0, 3), (3, 4)])
    assert f(1.5) == 3.5


def test_x_values_that_collapse_as_floats_are_rejected():
    with pytest.raises(ValueError):
        Interpolator([(2 ** 53, 0), (2 ** 53 + 1, 10)])
    f = Interpolator([(2 ** 53, 0), (2 ** 53 + 2, 10)])
    assert f(2 ** 53 + 2) == 10.0
