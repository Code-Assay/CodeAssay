import math


def _check_values(values) -> list:
    if not isinstance(values, list) or any(
        isinstance(v, bool) or not isinstance(v, (int, float)) for v in values
    ):
        raise TypeError("values must be a list of int or float")
    if not values:
        raise ValueError("values must not be empty")
    if any(not math.isfinite(v) for v in values):
        raise ValueError("values must be finite")
    return sorted(float(v) for v in values)


def _quantile(sorted_values: list, fraction: float) -> float:
    position = (len(sorted_values) - 1) * fraction
    lower = math.floor(position)
    upper = min(lower + 1, len(sorted_values) - 1)
    frac = position - lower
    return sorted_values[lower] + (sorted_values[upper] - sorted_values[lower]) * frac


def quantile_bins(values: list, k: int) -> list:
    data = _check_values(values)
    if isinstance(k, bool) or not isinstance(k, int) or k < 1:
        raise ValueError("k must be an int >= 1")
    if k > len(set(data)):
        raise ValueError("k must not exceed the number of distinct values")
    edges = [_quantile(data, i / k) for i in range(k + 1)]
    return [(edges[i - 1], edges[i]) for i in range(1, k + 1)]


def assign(values: list, bins: list) -> list:
    if not isinstance(bins, list) or not bins or any(
        not isinstance(b, tuple) or len(b) != 2 for b in bins
    ):
        raise ValueError("bins must be a non-empty list of pairs")
    edges = [bins[0][0]] + [b[1] for b in bins]
    if any(b[0] != edges[i] for i, b in enumerate(bins)) or any(
        edges[i] > edges[i + 1] for i in range(len(edges) - 1)
    ):
        raise ValueError("bins must be contiguous and in non-decreasing order")
    result = []
    for value in values:
        if not math.isfinite(value):
            raise ValueError(f"value {value} is not finite")
        if value < edges[0] or value > edges[-1]:
            raise ValueError(f"value {value} is outside the bins")
        if value == edges[-1]:
            result.append(len(bins) - 1)
            continue
        for index, b in enumerate(bins):
            if value < b[1]:
                result.append(index)
                break
    return result
