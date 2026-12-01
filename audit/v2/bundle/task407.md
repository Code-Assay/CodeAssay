# task407: Human-Readable Sizes and Disk Usage Report

## Description

Implement format_size(n: int, binary: bool = True) -> str, parse_size(text: str) -> int, and usage_report(root: str, depth: int = 1) -> list[tuple[str, int]]. format_size takes an int >= 0 (bool excluded; ValueError otherwise, also for a value so large that the reduced number does not fit a float, roughly above 10**320). Values below the unit base (1024 binary, 1000 decimal) are rendered as '<n> B'. Otherwise the value is divided by the base repeatedly while it is at least the base and units remain, and rendered with one decimal place followed by a space and the unit: KiB, MiB, GiB, TiB for binary and kB, MB, GB, TB for decimal, so format_size(1536) == '1.5 KiB' and format_size(1500, binary=False) == '1.5 kB'. parse_size accepts a number (int or decimal) followed by optional spaces and a unit, case-insensitively, where B or no unit means bytes, KiB/MiB/GiB/TiB use 1024 and kB/MB/GB/TB use 1000; the result is rounded to the nearest int; anything else raises ValueError. The number is unsigned, written as ASCII digits with an optional fraction like '1.5' (no sign, no exponent, no thousands separator), the arithmetic is exact so an integer byte count above 2**53 is returned unchanged, and a half rounds to the even integer as Python's round does. usage_report walks root (os.walk, symbolic links not followed, only regular files counted by os.path.getsize) and returns, for root itself as '.' and for every directory whose depth below root is at most depth, the pair (relative path with '/' separators, total bytes of all files under it recursively), sorted by bytes descending and then by path; depth must be an int >= 0 (bool excluded; ValueError) and a missing root raises FileNotFoundError. Example: with a/x (3 bytes), a/b/y (5 bytes) and z (1 byte), usage_report(root) == [('.', 9), ('a', 8)] and usage_report(root, depth=2) == [('.', 9), ('a', 8), ('a/b', 5)].

## Reference solution (src/solution.py)

```python
import os
import re
from fractions import Fraction

_BINARY = ["KiB", "MiB", "GiB", "TiB"]
_DECIMAL = ["kB", "MB", "GB", "TB"]
_UNITS = {u.lower(): 1024 ** (i + 1) for i, u in enumerate(_BINARY)}
_UNITS.update({u.lower(): 1000 ** (i + 1) for i, u in enumerate(_DECIMAL)})
_UNITS["b"] = 1
_UNITS[""] = 1
_SIZE = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*([A-Za-z]*)\s*$")


def format_size(n: int, binary: bool = True) -> str:
    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
        raise ValueError("n must be a non-negative int")
    base = 1024 if binary else 1000
    units = _BINARY if binary else _DECIMAL
    if n < base:
        return f"{n} B"
    value = Fraction(n)
    unit = None
    for candidate in units:
        value /= base
        unit = candidate
        if value < base:
            break
    try:
        return f"{float(value):.1f} {unit}"
    except OverflowError:
        raise ValueError("n is too large to render") from None


def parse_size(text: str) -> int:
    if not isinstance(text, str):
        raise ValueError("text must be a str")
    match = _SIZE.match(text)
    if not match:
        raise ValueError(f"cannot parse size {text!r}")
    number, unit = match.group(1), match.group(2).lower()
    if unit not in _UNITS:
        raise ValueError(f"unknown unit {match.group(2)!r}")
    return round(Fraction(number) * _UNITS[unit])


def usage_report(root: str, depth: int = 1) -> list:
    if not os.path.isdir(root):
        raise FileNotFoundError(root)
    if isinstance(depth, bool) or not isinstance(depth, int) or depth < 0:
        raise ValueError("depth must be a non-negative int")
    totals = {}
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        rel = os.path.relpath(dirpath, root).replace(os.sep, "/")
        totals.setdefault(rel, 0)
        size = 0
        for name in filenames:
            full = os.path.join(dirpath, name)
            if not os.path.islink(full) and os.path.isfile(full):
                size += os.path.getsize(full)
        parts = [] if rel == "." else rel.split("/")
        for k in range(len(parts) + 1):
            key = "/".join(parts[:k]) or "."
            totals[key] = totals.get(key, 0) + size
    rows = [(path, total) for path, total in totals.items()
            if path == "." or path.count("/") + 1 <= depth]
    return sorted(rows, key=lambda r: (-r[1], r[0]))
```

## Full test suite (tests/test_solution.py)

```python
import os

import pytest

from src.solution import format_size, parse_size, usage_report


def build(tmp_path):
    (tmp_path / "a" / "b").mkdir(parents=True)
    (tmp_path / "a" / "x").write_bytes(b"123")
    (tmp_path / "a" / "b" / "y").write_bytes(b"12345")
    (tmp_path / "z").write_bytes(b"1")
    return str(tmp_path)


def test_worked_examples(tmp_path):
    assert format_size(1536) == "1.5 KiB"
    assert format_size(1500, binary=False) == "1.5 kB"
    root = build(tmp_path)
    assert usage_report(root) == [(".", 9), ("a", 8)]
    assert usage_report(root, depth=2) == [(".", 9), ("a", 8), ("a/b", 5)]


def test_bytes_below_base():
    assert format_size(0) == "0 B"
    assert format_size(1023) == "1023 B"
    assert format_size(999, binary=False) == "999 B"
    assert format_size(1000, binary=False) == "1.0 kB"
    assert format_size(1024) == "1.0 KiB"


def test_larger_units_and_top_unit_overflow():
    assert format_size(5 * 1024 ** 2) == "5.0 MiB"
    assert format_size(3 * 1024 ** 3 + 1024 ** 2 * 512) == "3.5 GiB"
    assert format_size(2 * 1024 ** 4) == "2.0 TiB"
    assert format_size(2048 * 1024 ** 4) == "2048.0 TiB"
    assert format_size(7 * 10 ** 9, binary=False) == "7.0 GB"


def test_format_rejects_bad_values():
    for bad in (-1, True, 1.5, "10"):
        with pytest.raises(ValueError):
            format_size(bad)


def test_parse_units_case_insensitive():
    assert parse_size("10") == 10
    assert parse_size("10 B") == 10
    assert parse_size("1.5 KiB") == 1536
    assert parse_size("1.5kib") == 1536
    assert parse_size("1.5 kB") == 1500
    assert parse_size("2MB") == 2_000_000
    assert parse_size("1 GiB") == 1024 ** 3
    assert parse_size("1 tb") == 10 ** 12
    assert parse_size("  3 MiB ") == 3 * 1024 ** 2


def test_parse_rounds_to_nearest_int():
    assert parse_size("0.5 B") == 0
    assert parse_size("1.5 B") == 2
    assert parse_size("0.001 KiB") == 1


def test_parse_rejects_garbage():
    for bad in ("", "abc", "10 XB", "-1 kB", "1,5 kB", "1e3", 10):
        with pytest.raises(ValueError):
            parse_size(bad)


def test_round_trip_at_unit_boundaries():
    for n in (1024, 1024 ** 2, 1024 ** 3):
        assert parse_size(format_size(n)) == n
    for n in (1000, 10 ** 6):
        assert parse_size(format_size(n, binary=False)) == n


def test_usage_report_depth_zero_and_empty_directories(tmp_path):
    root = build(tmp_path)
    (tmp_path / "empty").mkdir()
    assert usage_report(root, depth=0) == [(".", 9)]
    assert usage_report(root, depth=1) == [(".", 9), ("a", 8), ("empty", 0)]


def test_usage_report_ties_sorted_by_path(tmp_path):
    for name in ("q", "p"):
        (tmp_path / name).mkdir()
        (tmp_path / name / "f").write_bytes(b"xx")
    assert usage_report(str(tmp_path)) == [(".", 4), ("p", 2), ("q", 2)]


def test_usage_report_ignores_symlinks(tmp_path):
    (tmp_path / "d").mkdir()
    (tmp_path / "d" / "f").write_bytes(b"12345")
    os.symlink(tmp_path / "d", tmp_path / "dlink")
    os.symlink(tmp_path / "d" / "f", tmp_path / "flink")
    assert usage_report(str(tmp_path)) == [(".", 5), ("d", 5)]


def test_usage_report_bad_arguments(tmp_path):
    with pytest.raises(FileNotFoundError):
        usage_report(str(tmp_path / "missing"))
    for bad in (-1, True, 1.0):
        with pytest.raises(ValueError):
            usage_report(str(tmp_path), depth=bad)


def test_exact_powers_move_to_the_next_unit_and_directory_sizes_add_up(tmp_path):
    assert format_size(1024 ** 2) == "1.0 MiB"
    assert format_size(1000 ** 3, binary=False) == "1.0 GB"
    (tmp_path / "d").mkdir()
    (tmp_path / "d" / "one").write_bytes(b"12345")
    (tmp_path / "d" / "two").write_bytes(b"12")
    (tmp_path / "top").write_bytes(b"1")
    assert usage_report(str(tmp_path)) == [(".", 8), ("d", 7)]


def test_parse_size_is_exact_for_large_integers_and_ties_round_to_even():
    assert parse_size("9007199254740993 B") == 9007199254740993
    assert parse_size("9007199254740993") == 9007199254740993
    assert parse_size("2.5 B") == 2
    assert parse_size("3.5 B") == 4
    for bad in ("+1 kB", "1. kB", ".5 kB", "1_000"):
        with pytest.raises(ValueError):
            parse_size(bad)


def test_format_size_of_very_large_values():
    assert format_size(2 ** 1000 * 1024 ** 4) == f"{2 ** 1000}.0 TiB"
    assert format_size(10 ** 27, binary=False) == "1000000000000000.0 TB"
    for huge in (2 ** 1024 * 1024 ** 4, 10 ** 400):
        with pytest.raises(ValueError):
            format_size(huge)
```
