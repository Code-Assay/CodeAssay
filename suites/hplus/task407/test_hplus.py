import pytest

from src.solution import format_size, parse_size, usage_report


def test_rule02_format_size_of_a_value_that_is_not_an_int_raises_value_error():
    """Rule 2: format_size takes an int [...] ValueError otherwise"""
    for bad in (2.0, "7", None, [5]):
        with pytest.raises(ValueError):
            format_size(bad)
    with pytest.raises(ValueError):
        format_size(12.0, binary=False)


def test_rule03_format_size_of_a_negative_int_raises_value_error():
    """Rule 3: format_size takes an int >= 0 [...] ValueError otherwise"""
    with pytest.raises(ValueError):
        format_size(-5)
    with pytest.raises(ValueError):
        format_size(-2048)
    with pytest.raises(ValueError):
        format_size(-1, binary=False)


def test_rule04_format_size_of_a_bool_raises_value_error():
    """Rule 4: (bool excluded; ValueError otherwise"""
    with pytest.raises(ValueError):
        format_size(False)
    with pytest.raises(ValueError):
        format_size(True, binary=False)


def test_rule06_value_below_the_base_is_rendered_in_bytes():
    """Rule 6: Values below the unit base [...] are rendered as '<n> B'"""
    assert format_size(7) == "7 B"
    assert format_size(512) == "512 B"
    assert format_size(1000) == "1000 B"
    assert format_size(17, binary=False) == "17 B"


def test_rule22_result_is_rounded_to_the_nearest_int():
    """Rule 22: the result is rounded to the nearest int"""
    assert parse_size("1.7 B") == 2
    assert parse_size("2.4 B") == 2
    assert parse_size("1.0006 kB") == 1001
    assert isinstance(parse_size("1.7 B"), int)


def test_rule28_large_integer_byte_counts_are_exact():
    """Rule 28: the arithmetic is exact so an integer byte count above 2**53 is returned unchanged"""
    assert parse_size("18014398509481985") == 18014398509481985
    assert parse_size("18014398509481985 B") == 18014398509481985
    assert parse_size("9007199254740993 kB") == 9007199254740993000


def test_rule29_half_rounds_to_the_even_integer():
    """Rule 29: and a half rounds to the even integer as Python's round does"""
    assert parse_size("4.5 B") == 4
    assert parse_size("5.5 B") == 6
    assert parse_size("6.5") == 6
    assert parse_size("0.0025 kB") == 2


def test_rule39_depth_that_is_not_an_int_raises_value_error(tmp_path):
    """Rule 39: depth must be an int [...] ValueError)"""
    for bad in (2.0, "1", None):
        with pytest.raises(ValueError):
            usage_report(str(tmp_path), depth=bad)


def test_rule40_negative_depth_raises_value_error(tmp_path):
    """Rule 40: depth must be an int >= 0 [...] ValueError)"""
    for bad in (-1, -2):
        with pytest.raises(ValueError):
            usage_report(str(tmp_path), depth=bad)


def test_rule41_bool_depth_raises_value_error(tmp_path):
    """Rule 41: (bool excluded; ValueError)"""
    for bad in (False, True):
        with pytest.raises(ValueError):
            usage_report(str(tmp_path), depth=bad)


def test_rule42_missing_root_raises_file_not_found_error(tmp_path):
    """Rule 42: and a missing root raises FileNotFoundError"""
    with pytest.raises(FileNotFoundError):
        usage_report(str(tmp_path / "nope"))
    with pytest.raises(FileNotFoundError):
        usage_report(str(tmp_path / "nope" / "deeper"), depth=2)
