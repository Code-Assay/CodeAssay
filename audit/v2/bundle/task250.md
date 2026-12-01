# task250: HTTP Date Parser and Formatter

## Description

Implement parse_http_date(text: str) -> int and format_http_date(timestamp: int) -> str. parse_http_date accepts the three HTTP-date formats of RFC 7231 and returns the Unix timestamp of the moment in UTC: the IMF-fixdate form 'Sun, 06 Nov 1994 08:49:37 GMT' (three-letter weekday, two-digit day, three-letter month, four-digit year, HH:MM:SS, the literal 'GMT'); the obsolete RFC 850 form 'Sunday, 06-Nov-94 08:49:37 GMT' (full weekday name, day-month-two-digit-year joined by hyphens, the literal 'GMT'), where a two-digit year 70 to 99 means 1970 to 1999 and 00 to 69 means 2000 to 2069; and the asctime form 'Sun Nov 6 08:49:37 1994' (day padded with a space to two characters, no timezone). The weekday given in the text must agree with the calendar date, otherwise ValueError. Any other layout, a digit or letter outside ASCII, a timezone other than GMT in the first two forms, an unknown month or weekday name, or an impossible date such as 31 Feb raises ValueError. Leading and trailing whitespace is stripped. Non-str input raises TypeError. format_http_date returns the IMF-fixdate form for a non-negative int timestamp (ValueError for negative or for a timestamp past the year 9999, TypeError for non-int; a bool is not accepted as an int). Example: parse_http_date('Sun, 06 Nov 1994 08:49:37 GMT') == 784111777, the same value for 'Sunday, 06-Nov-94 08:49:37 GMT' and for 'Sun Nov 6 08:49:37 1994', and format_http_date(784111777) == 'Sun, 06 Nov 1994 08:49:37 GMT'.

## Reference solution (src/solution.py)

```python
import calendar
import re
from datetime import datetime, timezone

_DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
_FULL_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

_IMF = re.compile(r"^(\w{3}), (\d{2}) (\w{3}) (\d{4}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
_RFC850 = re.compile(r"^(\w+), (\d{2})-(\w{3})-(\d{2}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
_ASCTIME = re.compile(r"^(\w{3}) (\w{3}) ( \d|\d{2}) (\d{2}):(\d{2}):(\d{2}) (\d{4})$", re.ASCII)


def _build(weekday: str, day: str, month: str, year: int, hh: str, mm: str, ss: str) -> int:
    if month not in _MONTHS:
        raise ValueError(f"unknown month: {month!r}")
    try:
        dt = datetime(year, _MONTHS.index(month) + 1, int(day), int(hh), int(mm), int(ss), tzinfo=timezone.utc)
    except ValueError as exc:
        raise ValueError(f"impossible date: {exc}") from None
    expected = _DAYS[dt.weekday()]
    if weekday not in (expected, _FULL_DAYS[dt.weekday()]):
        raise ValueError(f"weekday {weekday!r} does not match the date")
    return calendar.timegm(dt.timetuple())


def parse_http_date(text: str) -> int:
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    text = text.strip()
    m = _IMF.match(text)
    if m:
        wd, day, mon, year, hh, mm, ss = m.groups()
        return _build(wd, day, mon, int(year), hh, mm, ss)
    m = _RFC850.match(text)
    if m:
        wd, day, mon, yy, hh, mm, ss = m.groups()
        if wd not in _FULL_DAYS:
            raise ValueError("the RFC 850 form needs a full weekday name")
        year = int(yy)
        year += 1900 if year >= 70 else 2000
        return _build(wd, day, mon, year, hh, mm, ss)
    m = _ASCTIME.match(text)
    if m:
        wd, mon, day, hh, mm, ss, year = m.groups()
        return _build(wd, day.strip(), mon, int(year), hh, mm, ss)
    raise ValueError(f"unrecognized HTTP-date: {text!r}")


def format_http_date(timestamp: int) -> str:
    if not isinstance(timestamp, int) or isinstance(timestamp, bool):
        raise TypeError("timestamp must be an int")
    if timestamp < 0:
        raise ValueError("timestamp must be non-negative")
    try:
        dt = datetime.fromtimestamp(timestamp, tz=timezone.utc)
    except (OverflowError, OSError, ValueError):
        raise ValueError("timestamp is past the year 9999") from None
    return (f"{_DAYS[dt.weekday()]}, {dt.day:02d} {_MONTHS[dt.month - 1]} {dt.year:04d} "
            f"{dt.hour:02d}:{dt.minute:02d}:{dt.second:02d} GMT")
```

## Full test suite (tests/test_solution.py)

```python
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
```
