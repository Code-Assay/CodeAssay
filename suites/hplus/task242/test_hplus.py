import pytest

from src.solution import RangeNotSatisfiable, parse_range


def test_rule03_header_without_the_prefix_raises_value_error():
    """Rule 3: must start with the exact prefix 'bytes=' (ValueError otherwise)"""
    for header in ("items=0-5", "BYTES=0-5", "bytes:0-5", " bytes=0-5"):
        with pytest.raises(ValueError):
            parse_range(header, 100)


def test_rule04_size_of_another_type_raises_value_error():
    """Rule 4: must be an int [...] (ValueError otherwise)"""
    for size in (100.0, "100", None, [100]):
        with pytest.raises(ValueError):
            parse_range("bytes=0-5", size)


def test_rule05_negative_size_raises_value_error():
    """Rule 5: must be an int >= 0 [...] (ValueError otherwise)"""
    for header in ("bytes=-5", "bytes=2-3", "bytes=0-"):
        for size in (-1, -40):
            with pytest.raises(ValueError):
                parse_range(header, size)


def test_rule06_bool_size_raises_value_error():
    """Rule 6: that is not a bool (ValueError otherwise)"""
    for header in ("bytes=0-0", "bytes=-1", "bytes=0-"):
        with pytest.raises(ValueError):
            parse_range(header, True)


def test_rule12_spec_of_another_form_raises_value_error():
    """Rule 12: Any other form [...] raises ValueError"""
    for header in ("bytes=5", "bytes=0-1, 7", "bytes=0-1,-"):
        with pytest.raises(ValueError):
            parse_range(header, 100)


def test_rule13_empty_spec_raises_value_error():
    """Rule 13: including an empty spec"""
    for header in ("bytes=0-1,,2-3", "bytes=,0-1", "bytes=0-1, ,2-3"):
        with pytest.raises(ValueError):
            parse_range(header, 100)


def test_rule14_spec_with_non_digit_characters_raises_value_error():
    """Rule 14: non-digit characters"""
    for header in ("bytes=x-5, 0-1", "bytes=0-1, 2-3k", "bytes=1.5-3", "bytes=0x1-0x2"):
        with pytest.raises(ValueError):
            parse_range(header, 100)


def test_rule15_spec_with_two_dashes_raises_value_error():
    """Rule 15: or more than one dash"""
    for header in ("bytes=0--5", "bytes=--5", "bytes=0-1, 4-5-", "bytes=1-2-3-4"):
        with pytest.raises(ValueError):
            parse_range(header, 100)


def test_rule16_pairs_come_in_header_order():
    """Rule 16: The function returns one inclusive (start, end) pair per satisfiable spec, in header order"""
    assert parse_range("bytes=50-60, 0-9, 20-29", 100) == [(50, 60), (0, 9), (20, 29)]
    assert parse_range("bytes=8-9, 4-5, 0-1", 10) == [(8, 9), (4, 5), (0, 1)]


def test_rule20_first_position_after_last_is_unsatisfiable():
    """Rule 20: or for 'a-b', a > b"""
    assert parse_range("bytes=7-3, 0-1", 10) == [(0, 1)]
    assert parse_range("bytes=2-4, 9-8", 20) == [(2, 4)]
    with pytest.raises(RangeNotSatisfiable):
        parse_range("bytes=5-4", 10)


def test_rule21_suffix_of_zero_bytes_is_unsatisfiable():
    """Rule 21: for '-n', n == 0"""
    assert parse_range("bytes=0-2, -0", 8) == [(0, 2)]
    with pytest.raises(RangeNotSatisfiable):
        parse_range("bytes=-0", 8)


def test_rule22_suffix_on_empty_resource_is_unsatisfiable():
    """Rule 22: for '-n', n == 0 or size == 0"""
    with pytest.raises(RangeNotSatisfiable):
        parse_range("bytes=-3", 0)
    with pytest.raises(RangeNotSatisfiable):
        parse_range("bytes=-1, -500", 0)


def test_rule23_end_is_limited_to_the_last_byte():
    """Rule 23: For 'a-b', end is min(b, size - 1)"""
    assert parse_range("bytes=10-250", 64) == [(10, 63)]
    assert parse_range("bytes=3-3, 5-8", 8) == [(3, 3), (5, 7)]
