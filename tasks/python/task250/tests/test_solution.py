import pytest

from src.solution import format_http_date, parse_http_date

T = 784111777


def test_worked_examples_all_three_forms():
    assert parse_http_date("Sun, 06 Nov 1994 08:49:37 GMT") == T
    assert parse_http_date("Sunday, 06-Nov-94 08:49:37 GMT") == T
    assert parse_http_date("Sun Nov  6 08:49:37 1994") == T
    assert format_http_date(T) == "Sun, 06 Nov 1994 08:49:37 GMT"


def test_round_trip_of_epoch_and_recent_date():
    assert format_http_date(0) == "Thu, 01 Jan 1970 00:00:00 GMT"
    assert parse_http_date(format_http_date(1700000000)) == 1700000000


def test_wrong_weekday_raises_value_error():
    with pytest.raises(ValueError):
        parse_http_date("Mon, 06 Nov 1994 08:49:37 GMT")
    with pytest.raises(ValueError):
        parse_http_date("Monday, 06-Nov-94 08:49:37 GMT")


def test_two_digit_year_pivot():
    assert parse_http_date("Thursday, 01-Jan-70 00:00:00 GMT") == 0
    assert parse_http_date("Friday, 01-Jan-99 00:00:00 GMT") == 915148800
    assert parse_http_date("Saturday, 01-Jan-00 00:00:00 GMT") == 946684800
    assert parse_http_date("Tuesday, 01-Jan-69 00:00:00 GMT") == 3124224000


def test_timezone_other_than_gmt_raises_value_error():
    with pytest.raises(ValueError):
        parse_http_date("Sun, 06 Nov 1994 08:49:37 UTC")
    with pytest.raises(ValueError):
        parse_http_date("Sun, 06 Nov 1994 08:49:37 +0000")


def test_asctime_two_digit_day_and_padding():
    assert parse_http_date("Wed Nov 16 08:49:37 1994") == 784975777
    with pytest.raises(ValueError):
        parse_http_date("Sun Nov 6 08:49:37 1994")


def test_impossible_date_and_unknown_month_raise_value_error():
    with pytest.raises(ValueError):
        parse_http_date("Tue, 31 Feb 2015 00:00:00 GMT")
    with pytest.raises(ValueError):
        parse_http_date("Sun, 06 Foo 1994 08:49:37 GMT")
    with pytest.raises(ValueError):
        parse_http_date("Xyz, 06 Nov 1994 08:49:37 GMT")
    with pytest.raises(ValueError):
        parse_http_date("Xyzday, 06-Nov-94 08:49:37 GMT")


def test_whitespace_is_stripped():
    assert parse_http_date("  Sun, 06 Nov 1994 08:49:37 GMT\n") == T


def test_unrecognized_layout_raises_value_error():
    for bad in ("1994-11-06T08:49:37Z", "Sun, 6 Nov 1994 08:49:37 GMT", "", "Sun, 06 Nov 94 08:49:37 GMT"):
        with pytest.raises(ValueError):
            parse_http_date(bad)


def test_negative_or_non_int_timestamp_rejected():
    with pytest.raises(ValueError):
        format_http_date(-1)
    with pytest.raises(TypeError):
        format_http_date(1.5)
    with pytest.raises(TypeError):
        format_http_date(True)


def test_non_str_input_raises_type_error():
    with pytest.raises(TypeError):
        parse_http_date(None)


def test_time_field_bounds_are_checked():
    with pytest.raises(ValueError):
        parse_http_date("Sun, 06 Nov 1994 24:00:00 GMT")
    with pytest.raises(ValueError):
        parse_http_date("Sun, 06 Nov 1994 08:60:00 GMT")


def test_leap_day_is_accepted_when_valid():
    assert parse_http_date("Tue, 29 Feb 2000 00:00:00 GMT") == 951782400
    with pytest.raises(ValueError):
        parse_http_date("Thu, 29 Feb 2001 00:00:00 GMT")


def test_rfc850_form_rejects_abbreviated_weekday():
    with pytest.raises(ValueError):
        parse_http_date("Sun, 06-Nov-94 08:49:37 GMT")
    with pytest.raises(ValueError):
        parse_http_date("Sunday, 06 Nov 1994 08:49:37 GMT")


def test_non_ascii_digits_are_rejected():
    with pytest.raises(ValueError):
        parse_http_date("Sun, \u0660\u0666 Nov 1994 08:49:37 GMT")


def test_timestamp_past_year_9999_raises_value_error():
    assert format_http_date(253402300799) == "Fri, 31 Dec 9999 23:59:59 GMT"
    with pytest.raises(ValueError):
        format_http_date(253402300800)
    with pytest.raises(ValueError):
        format_http_date(10**20)


def test_asctime_zero_padded_day_is_accepted():
    assert parse_http_date("Sun Nov 06 08:49:37 1994") == parse_http_date("Sun Nov  6 08:49:37 1994")
