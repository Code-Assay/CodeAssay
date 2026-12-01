HOWS = ("inner", "left", "right", "outer")


def _fields(rows: list, on: str) -> list:
    seen: dict = {}
    for row in rows:
        for name in row:
            if name != on:
                seen.setdefault(name, None)
    return list(seen)


def join(left: list, right: list, on: str, how: str = "inner", suffixes: tuple = ("_l", "_r")) -> list:
    if how not in HOWS:
        raise ValueError(f"unknown how: {how!r}")
    if suffixes[0] == suffixes[1]:
        raise ValueError("suffixes must differ")
    for row in list(left) + list(right):
        if not isinstance(row, dict):
            raise TypeError("rows must be dicts")
    lf, rf = _fields(left, on), _fields(right, on)
    shared = set(lf) & set(rf)

    def out_name(name: str, side: int) -> str:
        return name + suffixes[side] if name in shared else name

    def merged(lrow, rrow) -> dict:
        key_source = lrow if lrow is not None else rrow
        result = {on: key_source.get(on)}
        for name in lf:
            result[out_name(name, 0)] = lrow.get(name) if lrow is not None else None
        for name in rf:
            result[out_name(name, 1)] = rrow.get(name) if rrow is not None else None
        return result

    by_key: dict = {}
    for idx, row in enumerate(right):
        if on in row:
            by_key.setdefault(row[on], []).append(idx)
    matched_right = set()
    output = []
    for lrow in left:
        matches = by_key.get(lrow[on], []) if on in lrow else []
        if matches:
            for idx in matches:
                matched_right.add(idx)
                output.append(merged(lrow, right[idx]))
        elif how in ("left", "outer"):
            output.append(merged(lrow, None))
    if how in ("right", "outer"):
        for idx, rrow in enumerate(right):
            if idx not in matched_right:
                output.append(merged(None, rrow))
    return output
