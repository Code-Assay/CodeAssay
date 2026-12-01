import pytest

from src.solution import bucketize

EVENTS = [(0, 1), (5, 2), (12, 3)]


def test_count_and_mean():
    events = [(1, 2.0), (2, 4.0), (11, 9.0)]
    assert bucketize(events, 0, 20, 10, "count") == [(0, 2), (10, 1)]
    assert bucketize(events, 0, 20, 10, "mean") == [(0, 3.0), (10, 9.0)]


def test_single_event():
    assert bucketize([(7.5, 4)], 0, 10, 2.5) == [(0.0, 0.0), (2.5, 0.0), (5.0, 0.0), (7.5, 4)]


def test_unknown_agg_raises_value_error():
    with pytest.raises(ValueError):
        bucketize(EVENTS, 0, 20, 10, "median")
    with pytest.raises(ValueError):
        bucketize([], 0, 20, 10, "Sum")


def test_last_bucket_shorter_when_range_not_a_multiple_of_width():
    events = [(24, 5), (24.9, 6), (25, 7)]
    assert bucketize(events, 0, 25, 10) == [(0, 0.0), (10, 0.0), (20, 11)]
    assert bucketize(events, 0, 30, 10) == [(0, 0.0), (10, 0.0), (20, 18)]


def test_custom_fill_only_for_empty_buckets():
    assert bucketize([(5, 2)], 0, 20, 10, fill=None) == [(0, 2), (10, None)]
    assert bucketize([(15, 0)], 0, 20, 10, "sum", fill=-1) == [(0, -1), (10, 0)]


def test_agg_validated_even_with_no_events_and_before_range_checks():
    with pytest.raises(ValueError):
        bucketize([], 0, 10, 1, "avg")
    with pytest.raises(ValueError):
        bucketize([(1, 1)], 5, 5, 0)
    assert bucketize([], 0, 1, 1, "min") == [(0, 0.0)]
