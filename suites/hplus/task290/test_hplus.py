import pytest

from src.solution import SegmentTree


def test_rule02_non_number_values_raise_type_error():
    """Rule 2: of numbers (TypeError for a non-number"""
    for bad in (["7"], ["a", "b"], [None], [[1], [2]]):
        with pytest.raises(TypeError):
            SegmentTree(bad)


def test_rule03_bool_values_raise_type_error():
    """Rule 3: TypeError for a non-number, bool included"""
    with pytest.raises(TypeError):
        SegmentTree([1, False, 3])
    with pytest.raises(TypeError):
        SegmentTree([True, 2.5])


def test_rule05_add_adds_delta_to_one_element():
    """Rule 5: add(index: int, delta) adds to one element"""
    t = SegmentTree([10, 20, 30, 40])
    t.add(1, 5)
    t.add(3, -15)
    t.add(1, 2)
    assert [t.get(i) for i in range(4)] == [10, 27, 30, 25]


def test_rule06_set_rejects_a_value_that_is_not_a_number():
    """Rule 6: a value [...] that is not a number [...] raises TypeError"""
    for bad in ("9", None, [2]):
        with pytest.raises(TypeError):
            SegmentTree([3]).set(0, bad)
    t = SegmentTree([3, 4, 5])
    with pytest.raises(TypeError):
        t.set(1, "4")


def test_rule07_add_rejects_a_delta_that_is_not_a_number():
    """Rule 7: or delta that is not a number [...] raises TypeError"""

    class Marker:
        def __radd__(self, other):
            return other

    t = SegmentTree([6, 7, 8])
    with pytest.raises(TypeError):
        t.add(1, Marker())
    with pytest.raises(TypeError):
        t.add(0, None)


def test_rule14_index_outside_the_range_raises_index_error():
    """Rule 14: set, add, and get raise IndexError for an index outside 0 .. n-1"""
    t = SegmentTree([4, 5, 6, 7, 8])
    for bad in (5, -1, 7, -5):
        with pytest.raises(IndexError):
            t.get(bad)
        with pytest.raises(IndexError):
            t.set(bad, 1)
        with pytest.raises(IndexError):
            t.add(bad, 1)


def test_rule15_index_that_is_not_an_int_raises_index_error():
    """Rule 15: and for an index that is not an int"""
    t = SegmentTree([4, 5, 6])
    for bad in (1.5, "1", None):
        with pytest.raises(IndexError):
            t.get(bad)
        with pytest.raises(IndexError):
            t.set(bad, 2)
        with pytest.raises(IndexError):
            t.add(bad, 2)


def test_rule16_bool_index_raises_index_error():
    """Rule 16: or is a bool"""
    t = SegmentTree([4, 5, 6])
    with pytest.raises(IndexError):
        t.get(False)
    with pytest.raises(IndexError):
        t.set(True, 9)
    with pytest.raises(IndexError):
        t.add(False, 1)


def test_rule19_query_with_lo_above_hi_raises_value_error():
    """Rule 19: when lo > hi"""
    t = SegmentTree([2, 4, 6, 8, 10])
    for lo, hi in ((3, 2), (5, 0), (4, 1)):
        with pytest.raises(ValueError):
            t.query(lo, hi)


def test_rule20_query_outside_zero_to_n_raises_value_error():
    """Rule 20: or when lo < 0 or hi > n"""
    t = SegmentTree([2, 4, 6, 8, 10])
    for lo, hi in ((-2, 3), (-1, 0), (0, 6), (2, 9)):
        with pytest.raises(ValueError):
            t.query(lo, hi)
