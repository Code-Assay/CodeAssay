import pytest

from src.solution import LoginGuard


def test_rule01_max_failures_below_one_raises_value_error():
    """Rule 1: raises ValueError if max_failures < 1"""
    with pytest.raises(ValueError):
        LoginGuard(0, 30.0, 120.0)
    with pytest.raises(ValueError):
        LoginGuard(-2, 30.0, 120.0)


def test_rule02_window_seconds_of_zero_or_less_raises_value_error():
    """Rule 2: window_seconds <= 0"""
    with pytest.raises(ValueError):
        LoginGuard(2, 0.0, 45.0)
    with pytest.raises(ValueError):
        LoginGuard(2, -0.5, 45.0)


def test_rule03_lockout_seconds_of_zero_or_less_raises_value_error():
    """Rule 3: or lockout_seconds <= 0"""
    with pytest.raises(ValueError):
        LoginGuard(2, 45.0, 0.0)
    with pytest.raises(ValueError):
        LoginGuard(2, 45.0, -30.0)


def test_rule05_no_now_and_no_clock_raises_value_error():
    """Rule 5: if clock is also None it raises ValueError"""
    g = LoginGuard(2, 45.0, 90.0)
    g.record_failure("kim", 5.0)
    with pytest.raises(ValueError):
        g.retry_after("kim")
    with pytest.raises(ValueError):
        g.record_success("kim")
    with pytest.raises(ValueError):
        g.is_locked("kim", None)
    with pytest.raises(ValueError):
        g.record_failure("kim", now=None)


def test_rule06_record_failure_returns_none():
    """Rule 6: record_failure(user: str, now=None) -> None"""
    g = LoginGuard(2, 45.0, 90.0)
    assert g.record_failure("ann", 1.0) is None
    assert g.record_failure("ann", 2.0) is None
    assert g.record_failure("ann", 3.0) is None


def test_rule07_record_success_returns_none():
    """Rule 7: record_success(user: str, now=None) -> None"""
    g = LoginGuard(2, 45.0, 90.0)
    assert g.record_success("ann", 1.0) is None
    g.record_failure("ann", 2.0)
    assert g.record_success("ann", 3.0) is None


def test_rule12_retry_after_is_zero_when_the_user_is_not_locked():
    """Rule 12: and 0.0 otherwise"""
    g = LoginGuard(2, 50.0, 40.0)
    g.record_failure("ann", 200.0)
    g.record_failure("ann", 205.0)
    assert g.retry_after("ann", 245.5) == 0.0
    assert g.retry_after("ann", 900.0) == 0.0
    g.record_failure("bea", 200.0)
    assert g.retry_after("bea", 201.0) == 0.0


def test_rule20_record_success_clears_the_failure_history():
    """Rule 20: record_success clears the user's failure history"""
    g = LoginGuard(2, 100.0, 50.0)
    g.record_failure("ann", 10.0)
    g.record_success("ann", 11.0)
    g.record_failure("ann", 12.0)
    assert g.is_locked("ann", 12.0) is False
    h = LoginGuard(4, 100.0, 50.0)
    for t in (0.0, 1.0, 2.0):
        h.record_failure("bea", t)
    h.record_success("bea", 3.0)
    for t in (4.0, 5.0, 6.0):
        h.record_failure("bea", t)
    assert h.is_locked("bea", 6.0) is False


def test_rule21_record_success_clears_an_active_lock():
    """Rule 21: and any active lock"""
    g = LoginGuard(1, 30.0, 500.0)
    g.record_failure("ann", 7.0)
    g.record_success("ann", 8.0)
    assert g.is_locked("ann", 8.0) is False
    assert g.is_locked("ann", 100.0) is False
    assert g.retry_after("ann", 100.0) == 0.0


def test_rule22_user_with_no_history_is_not_locked():
    """Rule 22: A user with no history is not locked"""
    g = LoginGuard(2, 30.0, 500.0)
    assert g.is_locked("never-seen", 42.0) is False
    g.record_failure("other", 43.0)
    g.record_failure("other", 44.0)
    assert g.is_locked("never-seen", 45.0) is False


def test_rule23_user_with_no_history_has_retry_after_zero():
    """Rule 23: and has retry_after 0.0"""
    g = LoginGuard(2, 30.0, 500.0)
    assert g.retry_after("never-seen", 42.0) == 0.0
    g.record_failure("other", 43.0)
    g.record_failure("other", 44.0)
    assert g.retry_after("never-seen", 45.0) == 0.0
