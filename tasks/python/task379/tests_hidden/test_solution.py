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


def test_attempt_below_one_or_bool_raises():
    with pytest.raises(ValueError):
        backoff_schedule(429, None, 0, 0)
    with pytest.raises(TypeError):
        backoff_schedule(429, None, True, 0)
    with pytest.raises(TypeError):
        backoff_schedule(429, None, 1.0, 0)


def test_negative_or_non_numeric_value_raises_value_error():
    for bad in ("-1", "abc", "", "5 ", " 5", "1.5"):
        with pytest.raises(ValueError):
            parse_retry_after(bad, 0)


def test_base_scales_the_schedule():
    assert backoff_schedule(429, None, 2, 0, base=0.5) == 1.0
    assert backoff_schedule(429, None, 1, 0, base=0.5) == 0.5
    assert backoff_schedule(429, None, 3, 0, base=2.0, cap=100.0) == 8.0
    assert isinstance(backoff_schedule(429, "5", 1, 0), float)


def test_non_retryable_statuses_return_none():
    for status in (200, 400, 500, 501, 504, 428, 430):
        assert backoff_schedule(status, "5", 1, 0) is None


def test_non_str_value_raises_value_error():
    with pytest.raises(ValueError):
        parse_retry_after(5, 0)
    with pytest.raises(ValueError):
        parse_retry_after(None, 0)


def test_date_without_zone_is_treated_as_utc():
    assert parse_retry_after("Wed, 21 Oct 2015 07:28:00 -0000", DATE_TS - 5) == 5
    assert parse_retry_after("Wed, 21 Oct 2015 09:28:00 +0200", DATE_TS - 5) == 5
    assert parse_retry_after("Wed, 21 Oct 2015 07:28:00", DATE_TS - 5) == 5


def test_padded_dates_are_rejected_and_huge_attempts_return_the_cap():
    for bad in (" Wed, 21 Oct 2015 07:28:00 GMT", "Wed, 21 Oct 2015 07:28:00 GMT ", "\tWed, 21 Oct 2015 07:28:00 GMT"):
        with pytest.raises(ValueError):
            parse_retry_after(bad, 0)
    assert backoff_schedule(502, None, 1025, 0) == 60.0
    assert backoff_schedule(503, None, 5000, 0, base=0.5, cap=10.0) == 10.0
