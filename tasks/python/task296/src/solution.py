def _check(items, capacity) -> None:
    if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 0:
        raise ValueError("capacity must be a non-negative int")
    names = set()
    for item in items:
        if (not isinstance(item, tuple) or len(item) != 3 or not isinstance(item[0], str)
                or any(isinstance(x, bool) or not isinstance(x, int) for x in item[1:])):
            raise ValueError("each item must be a (str, int, int) triple")
        if item[1] < 0 or item[2] < 0:
            raise ValueError("weights and values must be non-negative")
        if item[0] in names:
            raise ValueError(f"duplicate name: {item[0]!r}")
        names.add(item[0])


def knapsack(items: list, capacity: int) -> tuple:
    _check(items, capacity)
    n = len(items)
    # best[c] = (value, -weight, chosen index tuple as a negative-lex key) with a plain
    # tuple ordering so that max() applies the tie rules: value up, weight down,
    # earlier indices preferred.
    empty = (0, 0, ())
    best = [empty] * (capacity + 1)
    for i in range(n - 1, -1, -1):
        name, weight, value = items[i]
        if value == 0 or weight > capacity:
            continue
        for c in range(capacity, weight - 1, -1):
            without = best[c]
            base = best[c - weight]
            with_item = (base[0] + value, base[1] - weight, (i,) + base[2])
            if _better(with_item, without):
                best[c] = with_item
        if weight == 0:
            for c in range(capacity + 1):
                base = best[c]
                best[c] = (base[0] + value, base[1], (i,) + base[2]) if i not in base[2] else base
    value, neg_weight, chosen = best[capacity]
    return value, [items[i][0] for i in sorted(chosen)]


def _better(a: tuple, b: tuple) -> bool:
    if a[0] != b[0]:
        return a[0] > b[0]
    if a[1] != b[1]:
        return a[1] > b[1]
    return a[2] < b[2]
