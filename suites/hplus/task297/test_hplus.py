from decimal import Decimal
from fractions import Fraction

import pytest

from src.solution import IntervalIndex


def test_rule02_entry_that_is_not_a_tuple_or_list_raises_type_error():
    """Rule 2: an entry that is not a tuple or list [...] raises TypeError"""
    for bad in (range(1, 3), {0: 1, 1: 2}, {3.0, 4.0}):
        with pytest.raises(TypeError):
            IntervalIndex([bad])


def test_rule04_bound_that_is_not_an_int_or_float_raises_type_error():
    """Rule 4: a bound that is not an int or float raises TypeError"""
    for bad in ((Fraction(1, 2), Fraction(3, 2)), (Decimal("1"), Decimal("2")), ("3", "7")):
        with pytest.raises(TypeError):
            IntervalIndex([bad])


def test_rule17_added_interval_is_seen_by_later_queries():
    """Rule 17: add(start, end) -> int appends an interval"""
    idx = IntervalIndex([(0, 2), (20, 21)])
    idx.add(5, 9)
    assert idx.stab(7) == [2]
    assert idx.overlapping(8, 30) == [1, 2]
    empty = IntervalIndex([])
    empty.add(1, 4)
    assert empty.stab(2) == [0]


def test_rule19_add_returns_the_index_of_the_new_interval():
    """Rule 19: and returns its index"""
    idx = IntervalIndex([(2, 3), (0, 1)])
    assert idx.add(7, 9) == 2
    assert idx.add(-5, -4) == 3
    assert IntervalIndex([]).add(1, 1) == 0
