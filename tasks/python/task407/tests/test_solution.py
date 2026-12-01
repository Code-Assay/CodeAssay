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
