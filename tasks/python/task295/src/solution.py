import bisect


def _check(values) -> None:
    for v in values:
        if isinstance(v, bool):
            raise TypeError("bool values are not allowed")


def _piles(values, strict: bool):
    """Return (tails_index, predecessor) for patience sorting."""
    tails = []          # value at the top of each pile
    tails_idx = []      # index in values of that top element
    prev = [-1] * len(values)
    for i, v in enumerate(values):
        pos = bisect.bisect_left(tails, v) if strict else bisect.bisect_right(tails, v)
        if pos == len(tails):
            tails.append(v)
            tails_idx.append(i)
        else:
            tails[pos] = v
            tails_idx[pos] = i
        prev[i] = tails_idx[pos - 1] if pos > 0 else -1
    return tails_idx, prev


def lis(values: list) -> list:
    _check(values)
    if not values:
        return []
    tails_idx, prev = _piles(values, strict=True)
    out = []
    i = tails_idx[-1]
    while i != -1:
        out.append(values[i])
        i = prev[i]
    out.reverse()
    return out


def lis_length(values: list) -> int:
    _check(values)
    return len(_piles(values, strict=True)[0])


def longest_non_decreasing(values: list) -> int:
    _check(values)
    return len(_piles(values, strict=False)[0])
