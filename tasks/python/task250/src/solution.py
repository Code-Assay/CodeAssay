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
