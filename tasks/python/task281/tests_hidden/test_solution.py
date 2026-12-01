import pytest

from src.solution import bucketize

EVENTS = [(0, 1), (5, 2), (12, 3)]


def test_worked_example_from_description():
    assert bucketize(EVENTS, 0, 20, 10) == [(0, 3), (10, 3)]
    assert bucketize(EVENTS, 0, 25, 10, "count") == [(0, 2), (10, 1), (20, 0.0)]


def test_empty_events_give_fill_in_every_bucket():
    assert bucketize([], 0, 30, 10) == [(0, 0.0), (10, 0.0), (20, 0.0)]
    assert bucketize([], 0, 30, 10, "count") == [(0, 0.0), (10, 0.0), (20, 0.0)]


def test_bad_width_or_range_raises_value_error():
    with pytest.raises(ValueError):
        bucketize(EVENTS, 0, 20, 0)
    with pytest.raises(ValueError):
        bucketize(EVENTS, 0, 20, -1)
    with pytest.raises(ValueError):
        bucketize(EVENTS, 20, 20, 10)
    with pytest.raises(ValueError):
        bucketize(EVENTS, 21, 20, 10)


def test_range_boundaries_are_half_open():
    events = [(-0.001, 100), (0, 1), (19.999, 2), (20, 100), (25, 100)]
    assert bucketize(events, 0, 20, 10) == [(0, 1), (10, 2)]


def test_max_and_min():
    events = [(1, 5), (2, -3), (3, 8), (15, 4)]
    assert bucketize(events, 0, 20, 10, "max") == [(0, 8), (10, 4)]
    assert bucketize(events, 0, 20, 10, "min") == [(0, -3), (10, 4)]


def test_event_on_bucket_boundary_goes_to_the_later_bucket():
    events = [(9.999, 1), (10, 2), (10.001, 4)]
    assert bucketize(events, 0, 20, 10) == [(0, 1), (10, 6)]
    assert bucketize([(103, 1), (105, 2), (106, 3)], 100, 108, 3) == [(100, 0.0), (103, 3), (106, 3)]
