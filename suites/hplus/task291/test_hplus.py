import pytest

from src.solution import Fenwick


def test_rule05_get_is_exact_next_to_a_much_larger_element():
    """Rule 5: taken from a separately kept list of element values rather than as a difference of prefix sums, so it stays exact for floats of mixed magnitude"""
    f = Fenwick(4)
    f.add(0, 1e9)
    f.add(1, 0.1)
    f.add(3, 2.5e-7)
    assert f.get(1) == 0.1
    assert f.get(3) == 2.5e-7
    g = Fenwick(3)
    g.add(0, 1e17)
    g.add(2, 3.0)
    assert g.get(2) == 3.0


def test_rule08_range_sum_with_lo_above_hi_raises_value_error():
    """Rule 8: raises ValueError when lo > hi"""
    f = Fenwick(6)
    for i, v in enumerate([2, 0, 5, 1, 0, 4]):
        f.add(i, v)
    for lo, hi in ((4, 1), (5, 0), (3, 2)):
        with pytest.raises(ValueError):
            f.range_sum(lo, hi)


def test_rule12_add_below_zero_raises_value_error():
    """Rule 12: add raises ValueError when the element would become negative"""
    f = Fenwick(5)
    with pytest.raises(ValueError):
        f.add(2, -1)
    g = Fenwick(5)
    g.add(4, 7)
    with pytest.raises(ValueError):
        g.add(4, -8)
    h = Fenwick(2)
    h.add(0, 2.5)
    with pytest.raises(ValueError):
        h.add(0, -2.75)


def test_rule13_index_that_is_not_an_int_raises_index_error():
    """Rule 13: Every index argument must be an int [...] otherwise IndexError"""
    f = Fenwick(4)
    with pytest.raises(IndexError):
        f.get("1")
    with pytest.raises(IndexError):
        f.prefix_sum(None)
    with pytest.raises(IndexError):
        f.add(1.5, 1)
    with pytest.raises(IndexError):
        f.range_sum(0.0, 2)
    with pytest.raises(IndexError):
        f.range_sum(0, 2.0)


def test_rule14_bool_index_raises_index_error():
    """Rule 14: (bool excluded)"""
    f = Fenwick(4)
    with pytest.raises(IndexError):
        f.get(False)
    with pytest.raises(IndexError):
        f.prefix_sum(False)
    with pytest.raises(IndexError):
        f.range_sum(False, 2)
    with pytest.raises(IndexError):
        f.range_sum(1, True)


def test_rule15_index_outside_the_range_raises_index_error():
    """Rule 15: in 0 .. size-1, otherwise IndexError"""
    f = Fenwick(5)
    for bad in (-2, -5, 5, 12):
        with pytest.raises(IndexError):
            f.get(bad)
    with pytest.raises(IndexError):
        f.prefix_sum(-3)
    with pytest.raises(IndexError):
        f.range_sum(-1, 3)
    with pytest.raises(IndexError):
        f.range_sum(2, 9)
