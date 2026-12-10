import pytest
from src.solution import histogram


def test_rule04_bin_edges_are_floats_for_integer_data():
    """Rule 4: Bin edges are floats"""
    for data, bins in (([2, 4, 6, 8, 10], 2), ([0, 3, 9], 3)):
        result = histogram(data, bins)
        assert len(result) >= 1
        for start, end, _count in result:
            assert isinstance(start, float)
            assert isinstance(end, float)


def test_rule07_bins_below_one_raise_value_error():
    """Rule 7: Raises ValueError if bins < 1"""
    with pytest.raises(ValueError):
        histogram([4.0, 8.0, 9.0], 0)
    with pytest.raises(ValueError):
        histogram([4.0, 8.0, 9.0], -2)
