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
