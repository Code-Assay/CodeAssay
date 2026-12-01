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
