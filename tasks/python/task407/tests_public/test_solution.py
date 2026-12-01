import os

import pytest

from src.solution import format_size, parse_size, usage_report


def build(tmp_path):
    (tmp_path / "a" / "b").mkdir(parents=True)
    (tmp_path / "a" / "x").write_bytes(b"123")
    (tmp_path / "a" / "b" / "y").write_bytes(b"12345")
    (tmp_path / "z").write_bytes(b"1")
    return str(tmp_path)


def test_bytes_below_base():
    assert format_size(0) == "0 B"
    assert format_size(1023) == "1023 B"
    assert format_size(999, binary=False) == "999 B"
    assert format_size(1000, binary=False) == "1.0 kB"
    assert format_size(1024) == "1.0 KiB"


def test_format_rejects_bad_values():
    for bad in (-1, True, 1.5, "10"):
        with pytest.raises(ValueError):
            format_size(bad)


def test_parse_rounds_to_nearest_int():
    assert parse_size("0.5 B") == 0
    assert parse_size("1.5 B") == 2
    assert parse_size("0.001 KiB") == 1


def test_round_trip_at_unit_boundaries():
    for n in (1024, 1024 ** 2, 1024 ** 3):
        assert parse_size(format_size(n)) == n
    for n in (1000, 10 ** 6):
        assert parse_size(format_size(n, binary=False)) == n


def test_usage_report_ties_sorted_by_path(tmp_path):
    for name in ("q", "p"):
        (tmp_path / name).mkdir()
        (tmp_path / name / "f").write_bytes(b"xx")
    assert usage_report(str(tmp_path)) == [(".", 4), ("p", 2), ("q", 2)]


def test_usage_report_bad_arguments(tmp_path):
    with pytest.raises(FileNotFoundError):
        usage_report(str(tmp_path / "missing"))
    for bad in (-1, True, 1.0):
        with pytest.raises(ValueError):
            usage_report(str(tmp_path), depth=bad)


def test_parse_size_is_exact_for_large_integers_and_ties_round_to_even():
    assert parse_size("9007199254740993 B") == 9007199254740993
    assert parse_size("9007199254740993") == 9007199254740993
    assert parse_size("2.5 B") == 2
    assert parse_size("3.5 B") == 4
    for bad in ("+1 kB", "1. kB", ".5 kB", "1_000"):
        with pytest.raises(ValueError):
            parse_size(bad)
