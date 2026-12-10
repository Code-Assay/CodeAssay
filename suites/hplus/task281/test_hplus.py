import pytest

from src.solution import bucketize


def test_rule03_unknown_agg_raises_value_error():
    """Rule 3: The function raises ValueError when agg is not one of 'sum', 'count', 'mean', 'max', or 'min'"""
    with pytest.raises(ValueError):
        bucketize([(1, 2)], 0, 10, 5, "total")
    with pytest.raises(ValueError):
        bucketize([(3, 4), (8, 1)], 0, 10, 5, "product")


def test_rule06_bad_arguments_raise_before_an_event_is_read():
    """Rule 6: these checks happen before any event is read"""
    for unreadable in ([None], [7]):
        with pytest.raises(ValueError):
            bucketize(unreadable, 0, 20, 10, "total")
        with pytest.raises(ValueError):
            bucketize(unreadable, 0, 20, 0)
        with pytest.raises(ValueError):
            bucketize(unreadable, 20, 0, 10)


def test_rule16_mean_is_sum_divided_by_number_of_events():
    """Rule 16: the sum divided by the number of events [...] for 'mean'"""
    events = [(0, 1), (1, 2), (6, 5.0), (7, 6.0), (8, 7.0)]
    assert bucketize(events, 0, 10, 5, "mean") == [(0, 1.5), (5, 6.0)]
    assert bucketize([(4, -3.0), (5, 0.5)], 4, 6, 2, "mean") == [(4, -1.25)]


def test_rule17_mean_of_ints_is_a_float():
    """Rule 17: as a float for 'mean'"""
    result = bucketize([(1, 2), (3, 4)], 0, 10, 10, "mean")
    assert isinstance(result[0][1], float)
    result = bucketize([(21, 7)], 20, 24, 2, "mean")
    assert isinstance(result[0][1], float)


def test_rule20_empty_bucket_holds_fill():
    """Rule 20: A bucket with no event holds fill"""
    assert bucketize([(12, 4)], 10, 16, 2, fill=-2.5) == [(10, -2.5), (12, 4), (14, -2.5)]
    assert bucketize([], 0, 6, 3, "sum", 1.5) == [(0, 1.5), (3, 1.5)]


def test_rule21_empty_bucket_holds_fill_for_every_agg():
    """Rule 21: whatever agg is"""
    for agg in ("sum", "count", "mean", "max", "min"):
        result = bucketize([(3, 5)], 0, 12, 4, agg, fill=-9.5)
        assert result[1] == (4, -9.5)
        assert result[2] == (8, -9.5)
