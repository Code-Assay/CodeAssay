# task379: Retry-After Header Interpreter

## Description

Implement parse_retry_after(value: str, now: int) -> int and backoff_schedule(status: int, retry_after: str | None, attempt: int, now: int, base: float = 1.0, cap: float = 60.0) -> float | None. parse_retry_after returns the number of seconds to wait given the current Unix time now. When value consists only of ASCII digits it is returned as an int, so '0' gives 0 and '007' gives 7. Otherwise value must be an HTTP-date such as 'Wed, 21 Oct 2015 07:28:00 GMT' that email.utils.parsedate_to_datetime accepts; a date without a time zone is treated as UTC; the result is max(0, unix timestamp of the date - now). A value that is not a str, is empty, has surrounding whitespace, is negative, or is not a valid date raises ValueError. backoff_schedule returns the delay in seconds before the next attempt as a float, or None. attempt is validated first: a value that is not an int, or is a bool, raises TypeError, and an int below 1 raises ValueError. Then, for a status other than 429, 502, and 503 the result is None. For 429 and 503 with retry_after not None the result is float(parse_retry_after(retry_after, now)), and an invalid header raises ValueError. In every other retryable case (502 with any retry_after, or 429 and 503 with retry_after None) the result is min(cap, base * 2 ** (attempt - 1)), computed so that a very large attempt returns cap rather than overflowing. Example: parse_retry_after('120', 0) == 120, parse_retry_after('Wed, 21 Oct 2015 07:28:00 GMT', 1445412450) == 30, backoff_schedule(429, '5', 3, 0) == 5.0, backoff_schedule(502, None, 3, 0) == 4.0, and backoff_schedule(404, None, 1, 0) is None.

## Reference solution (src/solution.py)

```python
from datetime import timezone
from email.utils import parsedate_to_datetime

_RETRYABLE = {429, 502, 503}
_USES_HEADER = {429, 503}


def parse_retry_after(value: str, now: int) -> int:
    if not isinstance(value, str) or value == "" or value != value.strip():
        raise ValueError("Retry-After must be a non-empty string without surrounding whitespace")
    if value.isascii() and value.isdigit():
        return int(value)
    try:
        moment = parsedate_to_datetime(value)
    except (TypeError, ValueError, IndexError) as exc:
        raise ValueError(f"invalid Retry-After value: {value!r}") from exc
    if moment is None:
        raise ValueError(f"invalid Retry-After value: {value!r}")
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return max(0, int(moment.timestamp()) - now)


def backoff_schedule(
    status: int,
    retry_after: str | None,
    attempt: int,
    now: int,
    base: float = 1.0,
    cap: float = 60.0,
) -> float | None:
    if isinstance(attempt, bool) or not isinstance(attempt, int):
        raise TypeError("attempt must be an int")
    if attempt < 1:
        raise ValueError("attempt must be at least 1")
    if status not in _RETRYABLE:
        return None
    if status in _USES_HEADER and retry_after is not None:
        return float(parse_retry_after(retry_after, now))
    try:
        grown = base * 2.0 ** (attempt - 1)
    except OverflowError:
        grown = float("inf")
    return float(min(cap, grown))
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import backoff_schedule, parse_retry_after

DATE = "Wed, 21 Oct 2015 07:28:00 GMT"
DATE_TS = 1445412480


def test_example_from_description():
    assert parse_retry_after("120", 0) == 120
    assert parse_retry_after(DATE, 1445412450) == 30
    assert backoff_schedule(429, "5", 3, 0) == 5.0
    assert backoff_schedule(502, None, 3, 0) == 4.0
    assert backoff_schedule(404, None, 1, 0) is None


def test_http_date_in_past_gives_zero_and_future_gives_difference():
    assert parse_retry_after(DATE, DATE_TS - 90) == 90
    assert parse_retry_after(DATE, DATE_TS) == 0
    assert parse_retry_after(DATE, DATE_TS + 1) == 0
    assert parse_retry_after(DATE, DATE_TS - 1) == 1


def test_attempt_below_one_or_bool_raises():
    with pytest.raises(ValueError):
        backoff_schedule(429, None, 0, 0)
    with pytest.raises(TypeError):
        backoff_schedule(429, None, True, 0)
    with pytest.raises(TypeError):
        backoff_schedule(429, None, 1.0, 0)


def test_exponential_growth_is_capped():
    assert backoff_schedule(503, None, 1, 0) == 1.0
    assert backoff_schedule(503, None, 6, 0) == 32.0
    assert backoff_schedule(503, None, 7, 0) == 60.0
    assert backoff_schedule(503, None, 50, 0) == 60.0


def test_negative_or_non_numeric_value_raises_value_error():
    for bad in ("-1", "abc", "", "5 ", " 5", "1.5"):
        with pytest.raises(ValueError):
            parse_retry_after(bad, 0)


def test_502_ignores_retry_after_but_503_uses_it():
    assert backoff_schedule(503, "7", 1, 0) == 7.0
    assert backoff_schedule(502, "7", 1, 0) == 1.0
    assert backoff_schedule(502, "7", 4, 0) == 8.0
    assert backoff_schedule(429, DATE, 1, DATE_TS - 12) == 12.0


def test_base_scales_the_schedule():
    assert backoff_schedule(429, None, 2, 0, base=0.5) == 1.0
    assert backoff_schedule(429, None, 1, 0, base=0.5) == 0.5
    assert backoff_schedule(429, None, 3, 0, base=2.0, cap=100.0) == 8.0
    assert isinstance(backoff_schedule(429, "5", 1, 0), float)


def test_invalid_retry_after_raises_only_when_used():
    with pytest.raises(ValueError):
        backoff_schedule(429, "soon", 1, 0)
    with pytest.raises(ValueError):
        backoff_schedule(503, "", 1, 0)
    assert backoff_schedule(502, "soon", 1, 0) == 1.0


def test_non_retryable_statuses_return_none():
    for status in (200, 400, 500, 501, 504, 428, 430):
        assert backoff_schedule(status, "5", 1, 0) is None


def test_cap_reached_exactly_and_kept_afterwards():
    assert backoff_schedule(503, None, 3, 0, base=15.0) == 60.0
    assert backoff_schedule(503, None, 2, 0, base=15.0) == 30.0
    assert backoff_schedule(503, None, 4, 0, base=15.0) == 60.0
    assert backoff_schedule(503, None, 1, 0, base=90.0, cap=45.0) == 45.0


def test_non_str_value_raises_value_error():
    with pytest.raises(ValueError):
        parse_retry_after(5, 0)
    with pytest.raises(ValueError):
        parse_retry_after(None, 0)


def test_zero_and_leading_zeros():
    assert parse_retry_after("0", 0) == 0
    assert parse_retry_after("007", 0) == 7
    assert parse_retry_after("0", 999) == 0
    assert backoff_schedule(429, "0", 5, 0) == 0.0


def test_date_without_zone_is_treated_as_utc():
    assert parse_retry_after("Wed, 21 Oct 2015 07:28:00 -0000", DATE_TS - 5) == 5
    assert parse_retry_after("Wed, 21 Oct 2015 09:28:00 +0200", DATE_TS - 5) == 5
    assert parse_retry_after("Wed, 21 Oct 2015 07:28:00", DATE_TS - 5) == 5


def test_attempt_is_validated_before_status():
    with pytest.raises(ValueError):
        backoff_schedule(404, None, 0, 0)
    with pytest.raises(ValueError):
        backoff_schedule(429, "5", -3, 0)
    with pytest.raises(TypeError):
        backoff_schedule(200, None, "1", 0)


def test_padded_dates_are_rejected_and_huge_attempts_return_the_cap():
    for bad in (" Wed, 21 Oct 2015 07:28:00 GMT", "Wed, 21 Oct 2015 07:28:00 GMT ", "\tWed, 21 Oct 2015 07:28:00 GMT"):
        with pytest.raises(ValueError):
            parse_retry_after(bad, 0)
    assert backoff_schedule(502, None, 1025, 0) == 60.0
    assert backoff_schedule(503, None, 5000, 0, base=0.5, cap=10.0) == 10.0
```
