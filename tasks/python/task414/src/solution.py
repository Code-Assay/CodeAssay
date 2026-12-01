import math


def _check_values(values) -> None:
    if not isinstance(values, list) or any(
        isinstance(v, bool) or not isinstance(v, (int, float)) for v in values
    ):
        raise TypeError("values must be a list of numbers")


def _number(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def cusum(values: list, threshold: float, drift: float = 0.0, target=None) -> list:
    _check_values(values)
    if not _number(threshold) or not math.isfinite(threshold) or threshold <= 0:
        raise ValueError("threshold must be a finite positive number")
    if not _number(drift) or not math.isfinite(drift) or drift < 0:
        raise ValueError("drift must be a finite number >= 0")
    if not values:
        return []
    if target is None:
        target = sum(values) / len(values)
    elif not _number(target) or not math.isfinite(target):
        raise ValueError("target must be a finite number or None")
    s_pos = s_neg = 0.0
    detections = []
    for index, x in enumerate(values):
        deviation = x - target
        s_pos = max(0.0, s_pos + deviation - drift)
        s_neg = max(0.0, s_neg - deviation - drift)
        if s_pos > threshold or s_neg > threshold:
            detections.append(index)
            s_pos = s_neg = 0.0
    return detections


def _sse(segment: list) -> float:
    mean = sum(segment) / len(segment)
    return sum((x - mean) ** 2 for x in segment)


def best_split(values: list) -> tuple:
    _check_values(values)
    n = len(values)
    if n < 4:
        raise ValueError("best_split needs at least four values")
    best_k = None
    best_error = None
    for k in range(2, n - 1):
        error = _sse(values[:k]) + _sse(values[k:])
        if best_error is None or error < best_error:
            best_error = error
            best_k = k
    return best_k, best_error


def detect_shift(values: list):
    _check_values(values)
    if len(values) < 4:
        return None
    total = _sse(values)
    if total == 0:
        return None
    k, error = best_split(values)
    return k if error <= total / 2 else None
