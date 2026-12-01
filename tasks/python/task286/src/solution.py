import math


def _check(values) -> None:
    for v in values:
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise TypeError("values must be int or float")
        if isinstance(v, float) and math.isnan(v):
            raise ValueError("NaN is not allowed")


def rank_average(values: list) -> list:
    _check(values)
    n = len(values)
    order = sorted(range(n), key=lambda i: values[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and values[order[j + 1]] == values[order[i]]:
            j += 1
        avg = (i + 1 + j + 1) / 2
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def spearman(x: list, y: list) -> float:
    if len(x) != len(y):
        raise ValueError("x and y must have the same length")
    if len(x) < 2:
        raise ValueError("at least two pairs are required")
    rx, ry = rank_average(x), rank_average(y)
    n = len(rx)
    mx, my = sum(rx) / n, sum(ry) / n
    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    vx = sum((a - mx) ** 2 for a in rx)
    vy = sum((b - my) ** 2 for b in ry)
    if vx == 0 or vy == 0:
        raise ValueError("a constant list has no rank correlation")
    return round(cov / math.sqrt(vx * vy), 12)
