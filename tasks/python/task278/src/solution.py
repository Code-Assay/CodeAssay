def _check_values(values: list) -> None:
    for x in values:
        if isinstance(x, bool) or not isinstance(x, (int, float)):
            raise TypeError("values must contain only int or float")


def ema(values: list[float], alpha: float, warmup: int = 1) -> list[float | None]:
    """Exponential moving average seeded with the mean of the first warmup values."""
    if not 0 < alpha <= 1:
        raise ValueError("alpha must be in (0, 1]")
    if warmup < 1:
        raise ValueError("warmup must be at least 1")
    _check_values(values)
    n = len(values)
    if n == 0:
        return []
    if n < warmup:
        return [None] * n
    result: list[float | None] = [None] * (warmup - 1)
    previous = sum(values[:warmup]) / warmup
    result.append(round(float(previous), 10))
    for x in values[warmup:]:
        previous = alpha * x + (1 - alpha) * previous
        result.append(round(float(previous), 10))
    return result


def ema_span(values: list[float], span: int) -> list[float | None]:
    """EMA with alpha = 2 / (span + 1) and a warmup of one value."""
    if span < 1:
        raise ValueError("span must be at least 1")
    return ema(values, 2 / (span + 1), 1)
