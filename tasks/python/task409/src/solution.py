import math


def _number(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _check(samples, start, end) -> None:
    if not isinstance(samples, list):
        raise TypeError("samples must be a list")
    for pair in samples:
        if not isinstance(pair, tuple) or len(pair) != 2 or not all(_number(x) for x in pair):
            raise TypeError("each sample must be a (timestamp, value) pair of numbers")
    if not _number(start) or not _number(end):
        raise TypeError("start and end must be numbers")
    if any(not math.isfinite(ts) for ts, _ in samples) or not math.isfinite(start) or not math.isfinite(end):
        raise ValueError("timestamps, start and end must be finite")
    for i in range(1, len(samples)):
        if samples[i][0] <= samples[i - 1][0]:
            raise ValueError("timestamps must be strictly increasing")
    if end <= start:
        raise ValueError("end must be greater than start")
    if not samples or samples[0][0] > start:
        raise ValueError("no sample at or before start")


def integrate(samples: list, start: float, end: float) -> float:
    _check(samples, start, end)
    total = 0.0
    current = None
    for index, (ts, value) in enumerate(samples):
        if ts <= start:
            current = value
            continue
        segment_start = max(start, samples[index - 1][0])
        segment_end = min(end, ts)
        if segment_end > segment_start:
            total += (segment_end - segment_start) * current
        current = value
        if ts >= end:
            return float(total)
    last_ts = samples[-1][0]
    total += (end - max(start, last_ts)) * current
    return float(total)


def time_weighted_average(samples: list, start: float, end: float) -> float:
    return integrate(samples, start, end) / (end - start)
