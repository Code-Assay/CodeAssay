import pytest

from src.solution import format_http_date, parse_http_date


def test_rule01_parse_returns_an_int():
    """Rule 1: parse_http_date(text: str) -> int"""
    for text in ("Wed, 16 Nov 1994 08:49:37 GMT", "Wednesday, 16-Nov-94 08:49:37 GMT", "Wed Nov 16 08:49:37 1994"):
        assert isinstance(parse_http_date(text), int)


def test_rule04_full_weekday_name_in_imf_form_raises_value_error():
    """Rule 4: three-letter weekday"""
    for text in ("Wednesday, 16 Nov 1994 08:49:37 GMT", "Thursday, 01 Jan 1970 00:00:00 GMT"):
        with pytest.raises(ValueError):
            parse_http_date(text)


def test_rule06_full_month_name_in_imf_form_raises_value_error():
    """Rule 6: three-letter month"""
    for text in ("Sun, 06 November 1994 08:49:37 GMT", "Thu, 01 January 1970 00:00:00 GMT"):
        with pytest.raises(ValueError):
            parse_http_date(text)


def test_rule08_time_field_of_one_digit_raises_value_error():
    """Rule 8: HH:MM:SS"""
    for text in ("Sun, 06 Nov 1994 8:49:37 GMT", "Sun, 06 Nov 1994 08:49:7 GMT", "Thu, 01 Jan 1970 00:0:00 GMT"):
        with pytest.raises(ValueError):
            parse_http_date(text)


def test_rule10_three_letter_weekday_in_rfc850_form_raises_value_error():
    """Rule 10: full weekday name"""
    for text in ("Wed, 16-Nov-94 08:49:37 GMT", "Thu, 01-Jan-70 00:00:00 GMT"):
        with pytest.raises(ValueError):
            parse_http_date(text)


def test_rule11_rfc850_date_without_hyphens_or_with_long_year_raises_value_error():
    """Rule 11: day-month-two-digit-year joined by hyphens"""
    for text in ("Sunday, 06 Nov 94 08:49:37 GMT", "Wednesday, 16 Nov 94 08:49:37 GMT", "Sunday, 06-Nov-1994 08:49:37 GMT"):
        with pytest.raises(ValueError):
            parse_http_date(text)


def test_rule13_two_digit_year_below_70_is_read_as_20xx():
    """Rule 13: and 00 to 69 means 2000 to 2069"""
    assert parse_http_date("Tuesday, 29-Feb-00 00:00:00 GMT") == 951782400
    assert parse_http_date("Friday, 01-Jan-21 00:00:00 GMT") == 1609459200
    assert parse_http_date("Monday, 31-Dec-68 23:59:59 GMT") == 3124223999


def test_rule16_asctime_form_with_a_timezone_raises_value_error():
    """Rule 16: no timezone"""
    for text in ("Wed Nov 16 08:49:37 1994 GMT", "Sun Nov 06 08:49:37 1994 GMT"):
        with pytest.raises(ValueError):
            parse_http_date(text)


def test_rule25_whitespace_around_the_text_is_stripped():
    """Rule 25: Leading and trailing whitespace is stripped"""
    assert parse_http_date("\t Wed, 16 Nov 1994 08:49:37 GMT") == 784975777
    assert parse_http_date("Wed Nov 16 08:49:37 1994 \r\n") == 784975777
    assert parse_http_date("   Thursday, 01-Jan-70 00:00:00 GMT  ") == 0


def test_rule28_negative_timestamp_raises_value_error():
    """Rule 28: ValueError for negative"""
    for value in (-86400, -784111777):
        with pytest.raises(ValueError):
            format_http_date(value)


def test_rule29_timestamp_past_the_year_9999_raises_value_error():
    """Rule 29: or for a timestamp past the year 9999"""
    for value in (260000000000, 2 ** 70):
        with pytest.raises(ValueError):
            format_http_date(value)


def test_rule30_timestamp_that_is_not_an_int_raises_type_error():
    """Rule 30: TypeError for non-int"""
    for value in (784111777.0, 0.0, "784111777", None):
        with pytest.raises(TypeError):
            format_http_date(value)


def test_rule31_bool_timestamp_raises_type_error():
    """Rule 31: a bool is not accepted as an int"""
    for value in (False, True):
        with pytest.raises(TypeError):
            format_http_date(value)
