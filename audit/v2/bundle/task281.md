# task281: Time Bucket Aggregator

## Description

Implement bucketize(events: list[tuple[float, float]], start: float, end: float, width: float, agg: str = 'sum', fill: float = 0.0) -> list[tuple[float, float]]. Each event is a (timestamp, value) pair. The function raises ValueError when agg is not one of 'sum', 'count', 'mean', 'max', or 'min', when width <= 0, or when end <= start; these checks happen before any event is read. The number of buckets is math.ceil((end - start) / width) and bucket k starts at start + k * width, so the last bucket is shorter than width when end - start is not a multiple of width. An event with start <= timestamp < end belongs to bucket k = math.floor((timestamp - start) / width); an event with timestamp < start or timestamp >= end is ignored. The result holds one (bucket_start, aggregate) pair for every bucket from k = 0 up to the last one in order. For a bucket with at least one event the aggregate is the sum of the values for 'sum', the number of events for 'count', the sum divided by the number of events as a float for 'mean', and the largest or smallest value for 'max' and 'min'. A bucket with no event holds fill, whatever agg is. Worked example: bucketize([(0, 1), (5, 2), (12, 3)], 0, 20, 10) returns [(0, 3), (10, 3)] because the events at 0 and 5 fall into the bucket starting at 0 and sum to 3, and the event at 12 falls into the bucket starting at 10. With the same events, bucketize(events, 0, 25, 10, 'count') returns [(0, 2), (10, 1), (20, 0.0)].

## Reference solution (src/solution.py)

```python
import math

_AGGS = ("sum", "count", "mean", "max", "min")


def _aggregate(agg: str, values: list[float]) -> float:
    if agg == "sum":
        return sum(values)
    if agg == "count":
        return len(values)
    if agg == "mean":
        return sum(values) / len(values)
    if agg == "max":
        return max(values)
    return min(values)


def bucketize(events: list[tuple[float, float]], start: float, end: float,
              width: float, agg: str = "sum", fill: float = 0.0) -> list[tuple[float, float]]:
    """Aggregate (timestamp, value) events into fixed-width buckets over [start, end)."""
    if agg not in _AGGS:
        raise ValueError(f"unknown agg {agg!r}")
    if width <= 0:
        raise ValueError("width must be positive")
    if end <= start:
        raise ValueError("end must be greater than start")
    count = math.ceil((end - start) / width)
    buckets: list[list[float]] = [[] for _ in range(count)]
    for timestamp, value in events:
        if start <= timestamp < end:
            buckets[math.floor((timestamp - start) / width)].append(value)
    result = []
    for k, values in enumerate(buckets):
        aggregate = _aggregate(agg, values) if values else fill
        result.append((start + k * width, aggregate))
    return result
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import bucketize

EVENTS = [(0, 1), (5, 2), (12, 3)]


def test_worked_example_from_description():
    assert bucketize(EVENTS, 0, 20, 10) == [(0, 3), (10, 3)]
    assert bucketize(EVENTS, 0, 25, 10, "count") == [(0, 2), (10, 1), (20, 0.0)]


def test_count_and_mean():
    events = [(1, 2.0), (2, 4.0), (11, 9.0)]
    assert bucketize(events, 0, 20, 10, "count") == [(0, 2), (10, 1)]
    assert bucketize(events, 0, 20, 10, "mean") == [(0, 3.0), (10, 9.0)]


def test_empty_events_give_fill_in_every_bucket():
    assert bucketize([], 0, 30, 10) == [(0, 0.0), (10, 0.0), (20, 0.0)]
    assert bucketize([], 0, 30, 10, "count") == [(0, 0.0), (10, 0.0), (20, 0.0)]


def test_single_event():
    assert bucketize([(7.5, 4)], 0, 10, 2.5) == [(0.0, 0.0), (2.5, 0.0), (5.0, 0.0), (7.5, 4)]


def test_bad_width_or_range_raises_value_error():
    with pytest.raises(ValueError):
        bucketize(EVENTS, 0, 20, 0)
    with pytest.raises(ValueError):
        bucketize(EVENTS, 0, 20, -1)
    with pytest.raises(ValueError):
        bucketize(EVENTS, 20, 20, 10)
    with pytest.raises(ValueError):
        bucketize(EVENTS, 21, 20, 10)


def test_unknown_agg_raises_value_error():
    with pytest.raises(ValueError):
        bucketize(EVENTS, 0, 20, 10, "median")
    with pytest.raises(ValueError):
        bucketize([], 0, 20, 10, "Sum")


def test_range_boundaries_are_half_open():
    events = [(-0.001, 100), (0, 1), (19.999, 2), (20, 100), (25, 100)]
    assert bucketize(events, 0, 20, 10) == [(0, 1), (10, 2)]


def test_last_bucket_shorter_when_range_not_a_multiple_of_width():
    events = [(24, 5), (24.9, 6), (25, 7)]
    assert bucketize(events, 0, 25, 10) == [(0, 0.0), (10, 0.0), (20, 11)]
    assert bucketize(events, 0, 30, 10) == [(0, 0.0), (10, 0.0), (20, 18)]


def test_max_and_min():
    events = [(1, 5), (2, -3), (3, 8), (15, 4)]
    assert bucketize(events, 0, 20, 10, "max") == [(0, 8), (10, 4)]
    assert bucketize(events, 0, 20, 10, "min") == [(0, -3), (10, 4)]


def test_custom_fill_only_for_empty_buckets():
    assert bucketize([(5, 2)], 0, 20, 10, fill=None) == [(0, 2), (10, None)]
    assert bucketize([(15, 0)], 0, 20, 10, "sum", fill=-1) == [(0, -1), (10, 0)]


def test_event_on_bucket_boundary_goes_to_the_later_bucket():
    events = [(9.999, 1), (10, 2), (10.001, 4)]
    assert bucketize(events, 0, 20, 10) == [(0, 1), (10, 6)]
    assert bucketize([(103, 1), (105, 2), (106, 3)], 100, 108, 3) == [(100, 0.0), (103, 3), (106, 3)]


def test_agg_validated_even_with_no_events_and_before_range_checks():
    with pytest.raises(ValueError):
        bucketize([], 0, 10, 1, "avg")
    with pytest.raises(ValueError):
        bucketize([(1, 1)], 5, 5, 0)
    assert bucketize([], 0, 1, 1, "min") == [(0, 0.0)]
```
