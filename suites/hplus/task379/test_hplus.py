import pytest

from src.solution import backoff_schedule, parse_retry_after

STAMP = 1234567890
STAMP_DATE = "Fri, 13 Feb 2009 23:31:30 GMT"


def test_rule01_result_is_an_int():
    """Rule 1: parse_retry_after(value: str, now: int) -> int"""
    assert isinstance(parse_retry_after(STAMP_DATE, STAMP - 75), int)
    assert isinstance(parse_retry_after("15", 0), int)


def test_rule03_digits_that_are_not_ascii_are_not_a_number_of_seconds():
    """Rule 3: consists only of ASCII digits"""
    for value in ("١٢٣", "４２", "7٣"):
        with pytest.raises(ValueError):
            parse_retry_after(value, 0)


def test_rule07_date_before_now_gives_zero():
    """Rule 7: the result is max(0, unix timestamp of the date - now)"""
    assert parse_retry_after(STAMP_DATE, STAMP + 40) == 0
    assert parse_retry_after(STAMP_DATE, STAMP + 86400) == 0


def test_rule14_attempt_is_validated_before_the_status_is_used():
    """Rule 14: attempt is validated first"""
    with pytest.raises(ValueError):
        backoff_schedule(200, "5", 0, 0)
    with pytest.raises(ValueError):
        backoff_schedule(500, None, -2, 0)
    with pytest.raises(TypeError):
        backoff_schedule(418, None, True, 0)
    with pytest.raises(TypeError):
        backoff_schedule(301, "5", 2.0, 0)


def test_rule20_status_503_uses_the_header():
    """Rule 20: and 503 with retry_after not None the result is float(parse_retry_after(retry_after, now))"""
    assert backoff_schedule(503, "42", 2, 0) == 42.0
    assert backoff_schedule(503, STAMP_DATE, 1, STAMP - 18) == 18.0
    assert backoff_schedule(503, "0", 4, 0) == 0.0


def test_rule21_invalid_header_raises_value_error():
    """Rule 21: and an invalid header raises ValueError"""
    for status in (429, 503):
        for header in ("later", "-4", "12 "):
            with pytest.raises(ValueError):
                backoff_schedule(status, header, 2, 0)


def test_rule22_status_502_does_not_use_the_header():
    """Rule 22: 502 with any retry_after"""
    assert backoff_schedule(502, "30", 3, 0) == 4.0
    assert backoff_schedule(502, STAMP_DATE, 2, STAMP - 500) == 2.0
    assert backoff_schedule(502, "not a date", 5, 0) == 16.0
