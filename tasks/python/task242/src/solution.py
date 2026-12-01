import re

_SPEC = re.compile(r"^(\d*)-(\d*)$")


class RangeNotSatisfiable(ValueError):
    """Every byte-range-spec in the header lies outside the resource."""


def _one(spec: str, size: int) -> tuple[int, int] | None:
    m = _SPEC.match(spec)
    if m is None or (m.group(1) == "" and m.group(2) == ""):
        raise ValueError(f"malformed range spec: {spec!r}")
    first, last = m.group(1), m.group(2)
    if first == "":
        n = int(last)
        if n == 0 or size == 0:
            return None
        return max(size - n, 0), size - 1
    start = int(first)
    if start >= size:
        return None
    if last == "":
        return start, size - 1
    end = int(last)
    if start > end:
        return None
    return start, min(end, size - 1)


def parse_range(header: str, size: int) -> list[tuple[int, int]]:
    if not isinstance(size, int) or isinstance(size, bool) or size < 0:
        raise ValueError("size must be a non-negative int")
    if not isinstance(header, str) or not header.startswith("bytes="):
        raise ValueError("header must start with 'bytes='")
    specs = [part.strip() for part in header[len("bytes="):].split(",")]
    ranges = []
    for spec in specs:
        result = _one(spec, size)
        if result is not None:
            ranges.append(result)
    if not ranges:
        raise RangeNotSatisfiable("no satisfiable range")
    return ranges
