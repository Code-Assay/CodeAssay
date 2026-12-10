import pytest

from src.solution import StreamingMedian


def test_rule02_values_that_are_not_numbers_raise_value_error():
    """Rule 2: x must be an int or float [...] otherwise ValueError"""
    for bad in (None, "seven", [4]):
        s = StreamingMedian()
        with pytest.raises(ValueError):
            s.add(bad)


def test_rule03_bool_values_raise_value_error():
    """Rule 3: that is not a bool [...] otherwise ValueError"""
    for bad in (False, True):
        s = StreamingMedian()
        s.add(2)
        with pytest.raises(ValueError):
            s.add(bad)


def test_rule04_nan_raises_value_error():
    """Rule 4: and not NaN, otherwise ValueError"""
    empty = StreamingMedian()
    with pytest.raises(ValueError):
        empty.add(float("nan"))
    filled = StreamingMedian()
    filled.add(1.5)
    filled.add(-2)
    with pytest.raises(ValueError):
        filled.add(float("nan"))


def test_rule07_median_of_an_even_count_is_a_float():
    """Rule 7: (as a float)"""
    two = StreamingMedian()
    two.add(2)
    two.add(4)
    assert isinstance(two.median, float)
    four = StreamingMedian()
    for x in (10, 40, 20, 30):
        four.add(x)
    assert isinstance(four.median, float)
