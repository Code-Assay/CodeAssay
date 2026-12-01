import pytest

from src.solution import format_http_date, parse_http_date

T = 784111777


def test_worked_examples_all_three_forms():
    assert parse_http_date("Sun, 06 Nov 1994 08:49:37 GMT") == T
    assert parse_http_date("Sunday, 06-Nov-94 08:49:37 GMT") == T
    assert parse_http_date("Sun Nov  6 08:49:37 1994") == T
    assert format_http_date(T) == "Sun, 06 Nov 1994 08:49:37 GMT"


def test_wrong_weekday_raises_value_error():
    with pytest.raises(ValueError):
        parse_http_date("Mon, 06 Nov 1994 08:49:37 GMT")
    with pytest.raises(ValueError):
        parse_http_date("Monday, 06-Nov-94 08:49:37 GMT")


def test_timezone_other_than_gmt_raises_value_error():
    with pytest.raises(ValueError):
        parse_http_date("Sun, 06 Nov 1994 08:49:37 UTC")
    with pytest.raises(ValueError):
        parse_http_date("Sun, 06 Nov 1994 08:49:37 +0000")


def test_impossible_date_and_unknown_month_raise_value_error():
    with pytest.raises(ValueError):
        parse_http_date("Tue, 31 Feb 2015 00:00:00 GMT")
    with pytest.raises(ValueError):
        parse_http_date("Sun, 06 Foo 1994 08:49:37 GMT")
    with pytest.raises(ValueError):
        parse_http_date("Xyz, 06 Nov 1994 08:49:37 GMT")
    with pytest.raises(ValueError):
        parse_http_date("Xyzday, 06-Nov-94 08:49:37 GMT")


def test_unrecognized_layout_raises_value_error():
    for bad in ("1994-11-06T08:49:37Z", "Sun, 6 Nov 1994 08:49:37 GMT", "", "Sun, 06 Nov 94 08:49:37 GMT"):
        with pytest.raises(ValueError):
            parse_http_date(bad)


def test_non_str_input_raises_type_error():
    with pytest.raises(TypeError):
        parse_http_date(None)


def test_leap_day_is_accepted_when_valid():
    assert parse_http_date("Tue, 29 Feb 2000 00:00:00 GMT") == 951782400
    with pytest.raises(ValueError):
        parse_http_date("Thu, 29 Feb 2001 00:00:00 GMT")


def test_non_ascii_digits_are_rejected():
    with pytest.raises(ValueError):
        parse_http_date("Sun, \u0660\u0666 Nov 1994 08:49:37 GMT")


def test_asctime_zero_padded_day_is_accepted():
    assert parse_http_date("Sun Nov 06 08:49:37 1994") == parse_http_date("Sun Nov  6 08:49:37 1994")
