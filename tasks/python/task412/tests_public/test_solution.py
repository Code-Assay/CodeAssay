import pytest

from src.solution import Interpolator


def test_knots_exact_and_unsorted_input():
    f = Interpolator([(20, 5), (0, 1), (10, 3)])
    assert f(0) == 1.0 and f(10) == 3.0 and f(20) == 5.0
    assert f.x_min == 0.0 and f.x_max == 20.0
    assert isinstance(f(0), float)


def test_argument_type_errors():
    f = Interpolator([(0, 0), (1, 1)])
    for bad in ("1", None, True):
        with pytest.raises(TypeError):
            f(bad)
        with pytest.raises(TypeError):
            f.inverse(bad)


def test_inverse_increasing_and_decreasing():
    inc = Interpolator([(0, 0), (2, 10), (4, 12)])
    assert inc.inverse(5) == 1.0
    assert inc.inverse(11) == 3.0
    assert inc.inverse(12) == 4.0
    dec = Interpolator([(0, 10), (1, 5), (3, 1)])
    assert dec.inverse(7.5) == 0.5
    assert dec.inverse(3) == 2.0
    assert dec.inverse(10) == 0.0


def test_inverse_range_and_extrapolation():
    f = Interpolator([(0, 0), (10, 100)])
    with pytest.raises(ValueError):
        f.inverse(101)
    with pytest.raises(ValueError):
        f.inverse(-1)
    g = Interpolator([(0, 0), (10, 100)], extrapolate=True)
    assert g.inverse(150) == 15.0
    assert g.inverse(-50) == -5.0
    h = Interpolator([(0, 100), (10, 0)], extrapolate=True)
    assert h.inverse(110) == -1.0


def test_two_point_table_is_a_line():
    f = Interpolator([(1, 2), (3, 8)])
    for x in (1, 1.5, 2, 2.75, 3):
        assert f(x) == pytest.approx(2 + 3 * (x - 1))
        assert f.inverse(f(x)) == pytest.approx(x)


def test_inverse_rejects_flat_segments_inside_the_range():
    with pytest.raises(ValueError):
        Interpolator([(0, 0), (1, 1), (2, 1)]).inverse(0.5)
    with pytest.raises(ValueError):
        Interpolator([(0, 1), (1, 1), (2, 0)]).inverse(0.5)


def test_non_finite_coordinates_and_arguments_are_rejected():
    nan, inf = float("nan"), float("inf")
    for points in ([(0, 0), (nan, 1)], [(0, 0), (1, inf)]):
        with pytest.raises(ValueError):
            Interpolator(points)
    f = Interpolator([(0, 0), (10, 100)], extrapolate=True)
    for bad in (nan, inf, -inf):
        with pytest.raises(ValueError):
            f(bad)
        with pytest.raises(ValueError):
            f.inverse(bad)
