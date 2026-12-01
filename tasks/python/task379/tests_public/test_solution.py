import pytest

from src.solution import backoff_schedule, parse_retry_after

DATE = "Wed, 21 Oct 2015 07:28:00 GMT"
DATE_TS = 1445412480


def test_http_date_in_past_gives_zero_and_future_gives_difference():
    assert parse_retry_after(DATE, DATE_TS - 90) == 90
    assert parse_retry_after(DATE, DATE_TS) == 0
    assert parse_retry_after(DATE, DATE_TS + 1) == 0
    assert parse_retry_after(DATE, DATE_TS - 1) == 1


def test_exponential_growth_is_capped():
    assert backoff_schedule(503, None, 1, 0) == 1.0
    assert backoff_schedule(503, None, 6, 0) == 32.0
    assert backoff_schedule(503, None, 7, 0) == 60.0
    assert backoff_schedule(503, None, 50, 0) == 60.0


def test_502_ignores_retry_after_but_503_uses_it():
    assert backoff_schedule(503, "7", 1, 0) == 7.0
    assert backoff_schedule(502, "7", 1, 0) == 1.0
    assert backoff_schedule(502, "7", 4, 0) == 8.0
    assert backoff_schedule(429, DATE, 1, DATE_TS - 12) == 12.0


def test_invalid_retry_after_raises_only_when_used():
    with pytest.raises(ValueError):
        backoff_schedule(429, "soon", 1, 0)
    with pytest.raises(ValueError):
        backoff_schedule(503, "", 1, 0)
    assert backoff_schedule(502, "soon", 1, 0) == 1.0


def test_cap_reached_exactly_and_kept_afterwards():
    assert backoff_schedule(503, None, 3, 0, base=15.0) == 60.0
    assert backoff_schedule(503, None, 2, 0, base=15.0) == 30.0
    assert backoff_schedule(503, None, 4, 0, base=15.0) == 60.0
    assert backoff_schedule(503, None, 1, 0, base=90.0, cap=45.0) == 45.0


def test_zero_and_leading_zeros():
    assert parse_retry_after("0", 0) == 0
    assert parse_retry_after("007", 0) == 7
    assert parse_retry_after("0", 999) == 0
    assert backoff_schedule(429, "0", 5, 0) == 0.0


def test_attempt_is_validated_before_status():
    with pytest.raises(ValueError):
        backoff_schedule(404, None, 0, 0)
    with pytest.raises(ValueError):
        backoff_schedule(429, "5", -3, 0)
    with pytest.raises(TypeError):
        backoff_schedule(200, None, "1", 0)
