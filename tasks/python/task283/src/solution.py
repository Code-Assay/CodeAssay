import math

METHODS = ("average", "min", "max", "dense", "ordinal")


def rank(values: list, method: str = "average", descending: bool = False) -> list:
    if method not in METHODS:
        raise ValueError(f"unknown method: {method!r}")
    for v in values:
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise TypeError("values must be int or float")
        if isinstance(v, float) and math.isnan(v):
            raise ValueError("NaN is not rankable")
    n = len(values)
    order = sorted(range(n), key=lambda i: (-values[i] if descending else values[i], i))
    ranks: list = [0] * n
    position = 0
    dense = 0
    while position < n:
        end = position
        while end + 1 < n and values[order[end + 1]] == values[order[position]]:
            end += 1
        dense += 1
        for offset, idx in enumerate(order[position:end + 1]):
            if method == "average":
                ranks[idx] = (position + 1 + end + 1) / 2
            elif method == "min":
                ranks[idx] = position + 1
            elif method == "max":
                ranks[idx] = end + 1
            elif method == "dense":
                ranks[idx] = dense
            else:
                ranks[idx] = position + 1 + offset
        position = end + 1
    return ranks
