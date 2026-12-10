import pytest

from src.solution import Interpolator


def test_rule04_pair_of_wrong_shape_raises_type_error():
    """Rule 4: TypeError for a wrong shape"""
    for bad in ([(0, 0), (1, 2, 3)], [(0, 0), (1,)], [(0, 0, 0), (1, 1, 1)], [(0, 0), 5]):
        with pytest.raises(TypeError):
            Interpolator(bad)


def test_rule05_pairs_given_out_of_order_are_sorted_by_x():
    """Rule 5: the pairs are sorted by x on construction"""
    f = Interpolator([(4, 40), (1, 10), (3, 0), (2, 20)])
    assert f(1.5) == pytest.approx(15.0)
    assert f(2.5) == pytest.approx(10.0)
    assert f(3.5) == pytest.approx(20.0)


def test_rule08_nan_raises_value_error():
    """Rule 8: Coordinates and the arguments of __call__ and inverse must be finite; NaN [...] raises ValueError"""
    nan = float("nan")
    for points in ([(nan, 0), (1, 1)], [(0, nan), (1, 1)], [(0, 0), (1, 1), (2, nan)]):
        with pytest.raises(ValueError):
            Interpolator(points)
    for extrapolate in (False, True):
        f = Interpolator([(0, 0), (4, 8)], extrapolate=extrapolate)
        with pytest.raises(ValueError):
            f(nan)
        with pytest.raises(ValueError):
            f.inverse(nan)


def test_rule09_infinity_raises_value_error():
    """Rule 9: Coordinates and the arguments of __call__ and inverse must be finite; [...] infinity raises ValueError"""
    inf = float("inf")
    for points in ([(0, 0), (inf, 1)], [(-inf, 0), (1, 1)], [(0, inf), (1, 1)], [(0, 0), (1, -inf)]):
        with pytest.raises(ValueError):
            Interpolator(points)
    f = Interpolator([(0, 0), (4, 8)], extrapolate=True)
    for bad in (inf, -inf):
        with pytest.raises(ValueError):
            f(bad)
        with pytest.raises(ValueError):
            f.inverse(bad)


def test_rule12_knot_returns_its_own_y_exactly():
    """Rule 12: a knot returns its own y exactly"""
    f = Interpolator([(0, 2.8), (3, 0.7), (6, 2.7), (9, 0.2)])
    assert f(0) == 2.8
    assert f(3) == 0.7
    assert f(6) == 2.7
    assert f(9) == 0.2


def test_rule18_inverse_of_a_table_that_is_not_monotonic_raises_value_error():
    """Rule 18: it requires the y values to be [...] monotonic [...] over the whole table and raises ValueError otherwise"""
    for points in ([(0, 0), (1, 5), (2, 3)], [(0, 4), (1, 1), (2, 6)], [(0, 0), (1, 5), (2, 3), (3, 9)]):
        for extrapolate in (False, True):
            with pytest.raises(ValueError):
                Interpolator(points, extrapolate=extrapolate).inverse(2)


def test_rule19_inverse_of_a_table_with_equal_neighbouring_y_raises_value_error():
    """Rule 19: it requires the y values to be strictly monotonic"""
    for points in ([(0, 0), (1, 2), (2, 2), (3, 5)], [(0, 7), (1, 7), (2, 3)], [(0, 1), (1, 4), (2, 4)]):
        for extrapolate in (False, True):
            with pytest.raises(ValueError):
                Interpolator(points, extrapolate=extrapolate).inverse(3)


def test_rule20_inverse_of_a_decreasing_table():
    """Rule 20: (increasing or decreasing)"""
    dec = Interpolator([(0, 9), (2, 5), (6, 1)])
    assert dec.inverse(7) == pytest.approx(1.0)
    assert dec.inverse(3) == pytest.approx(4.0)
    assert dec.inverse(5) == pytest.approx(2.0)


def test_rule21_inverse_applies_the_extrapolate_rule():
    """Rule 21: it applies the same extrapolate rule for y outside the y range"""
    f = Interpolator([(0, 10), (4, 30), (6, 50)])
    with pytest.raises(ValueError):
        f.inverse(51)
    with pytest.raises(ValueError):
        f.inverse(9)
    g = Interpolator([(0, 10), (4, 30), (6, 50)], extrapolate=True)
    assert g.inverse(70) == pytest.approx(8.0)
    assert g.inverse(0) == pytest.approx(-2.0)


def test_rule22_x_min_and_x_max_give_the_end_knots():
    """Rule 22: The properties x_min and x_max give the end knots"""
    f = Interpolator([(-2.5, 4), (3, 9), (7, 1)])
    assert f.x_min == -2.5
    assert f.x_max == 7


def test_rule23_argument_that_is_not_a_number_raises_type_error():
    """Rule 23: A non-number argument to __call__ or inverse raises TypeError"""
    f = Interpolator([(0, 0), (4, 8)])
    for bad in ("2", "abc", [2], (2.0,)):
        with pytest.raises(TypeError):
            f(bad)
        with pytest.raises(TypeError):
            f.inverse(bad)
