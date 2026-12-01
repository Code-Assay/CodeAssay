# task242: HTTP Range Header Parser

## Description

Implement parse_range(header: str, size: int) -> list[tuple[int, int]] and class RangeNotSatisfiable(ValueError). header is the value of an HTTP Range header and must start with the exact prefix 'bytes=' (ValueError otherwise); size is the length of the resource in bytes and must be an int >= 0 that is not a bool (ValueError otherwise). After the prefix, specs are separated by commas with optional whitespace around each spec. A spec has one of three forms: 'a-b' (first and last byte positions, inclusive), 'a-' (from a to the end), or '-n' (the last n bytes). Any other form, including an empty spec, non-digit characters, or more than one dash, raises ValueError. The function returns one inclusive (start, end) pair per satisfiable spec, in header order, without merging overlaps. A spec is unsatisfiable and is dropped when: for 'a-b' or 'a-', a >= size, or for 'a-b', a > b; for '-n', n == 0 or size == 0. For 'a-b', end is min(b, size - 1); for 'a-', end is size - 1; for '-n', start is max(size - n, 0) and end is size - 1. If every spec is unsatisfiable, parse_range raises RangeNotSatisfiable. Example: parse_range('bytes=0-499, -100', 1000) == [(0, 499), (900, 999)]; parse_range('bytes=500-600', 400) raises RangeNotSatisfiable.

## Reference solution (src/solution.py)

```python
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
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import RangeNotSatisfiable, parse_range


def test_worked_example_two_specs():
    assert parse_range("bytes=0-499, -100", 1000) == [(0, 499), (900, 999)]


def test_open_ended_spec_runs_to_last_byte():
    assert parse_range("bytes=990-", 1000) == [(990, 999)]


def test_all_unsatisfiable_raises_range_not_satisfiable():
    with pytest.raises(RangeNotSatisfiable):
        parse_range("bytes=500-600", 400)


def test_end_is_clamped_to_size_minus_one():
    assert parse_range("bytes=0-5000", 1000) == [(0, 999)]


def test_start_at_size_boundary():
    assert parse_range("bytes=999-", 1000) == [(999, 999)]
    with pytest.raises(RangeNotSatisfiable):
        parse_range("bytes=1000-", 1000)


def test_missing_prefix_raises_value_error():
    with pytest.raises(ValueError):
        parse_range("0-499", 1000)
    with pytest.raises(ValueError):
        parse_range("Bytes=0-499", 1000)


def test_suffix_larger_than_size_starts_at_zero():
    assert parse_range("bytes=-5000", 1000) == [(0, 999)]


def test_suffix_zero_and_zero_size_are_unsatisfiable():
    assert parse_range("bytes=-0, 0-1", 10) == [(0, 1)]
    with pytest.raises(RangeNotSatisfiable):
        parse_range("bytes=-10", 0)


def test_range_not_satisfiable_is_a_value_error():
    assert issubclass(RangeNotSatisfiable, ValueError)


def test_malformed_specs_raise_value_error():
    for bad in ("bytes=", "bytes=a-b", "bytes=1-2-3", "bytes=1-2,", "bytes=-", "bytes= 1 - 2"):
        with pytest.raises(ValueError):
            parse_range(bad, 100)


def test_unsatisfiable_spec_is_dropped_but_others_kept():
    assert parse_range("bytes=300-200, 0-9", 100) == [(0, 9)]


def test_negative_size_raises_value_error():
    with pytest.raises(ValueError):
        parse_range("bytes=0-1", -1)


def test_overlapping_ranges_are_not_merged():
    assert parse_range("bytes=0-10,5-15", 100) == [(0, 10), (5, 15)]


def test_single_byte_range_and_bool_size():
    assert parse_range("bytes=5-5", 10) == [(5, 5)]
    with pytest.raises(ValueError):
        parse_range("bytes=0-1", True)
```
