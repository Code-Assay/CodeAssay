import math


def _number(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def percentile(values: list, p: float) -> float:
    if not isinstance(values, list) or any(not _number(v) for v in values):
        raise TypeError("values must be a list of numbers")
    if not values:
        raise ValueError("values must not be empty")
    if any(math.isnan(v) for v in values):
        raise ValueError("values must not contain NaN")
    if not _number(p) or p < 0 or p > 100:
        raise ValueError("p must be a number in 0..100")
    data = sorted(values)
    rank = (len(data) - 1) * p / 100
    lower = math.floor(rank)
    upper = min(lower + 1, len(data) - 1)
    frac = rank - lower
    low, high = data[lower], data[upper]
    if frac == 0:
        return float(low)
    diff = high - low
    if math.isinf(diff) and math.isfinite(low) and math.isfinite(high):
        # the difference overflowed although both values are finite
        return float(low * (1 - frac) + high * frac)
    return float(low + diff * frac)


def grouped_percentiles(rows: list, group: str, value: str, percentiles: list) -> dict:
    if not isinstance(rows, list) or not isinstance(percentiles, list):
        raise TypeError("rows and percentiles must be lists")
    if not rows or not percentiles:
        raise ValueError("rows and percentiles must not be empty")
    buckets = {}
    for row in rows:
        key = row[group]
        val = row[value]
        if not isinstance(key, str):
            raise TypeError("group values must be str")
        if not _number(val):
            raise TypeError("values must be numbers")
        buckets.setdefault(key, []).append(val)
    for p in percentiles:
        if not _number(p) or p < 0 or p > 100:
            raise ValueError("percentiles must be numbers in 0..100")
    return {
        key: {p: percentile(buckets[key], p) for p in percentiles}
        for key in sorted(buckets)
    }
