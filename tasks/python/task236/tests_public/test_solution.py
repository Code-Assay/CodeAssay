import pytest

from src.solution import LoginGuard


def fail_times(guard, user, times):
    for t in times:
        guard.record_failure(user, t)


def test_below_threshold_is_not_locked():
    g = LoginGuard(3, 60.0, 300.0)
    fail_times(g, "amy", [1.0, 2.0])
    assert g.is_locked("amy", 2.0) is False
    assert g.retry_after("amy", 2.0) == 0.0
    g.record_failure("amy", 3.0)
    assert g.is_locked("amy", 3.0) is True


def test_non_positive_parameters_raise():
    with pytest.raises(ValueError):
        LoginGuard(0, 60.0, 300.0)
    with pytest.raises(ValueError):
        LoginGuard(3, 0.0, 300.0)
    with pytest.raises(ValueError):
        LoginGuard(3, 60.0, 0.0)
    with pytest.raises(ValueError):
        LoginGuard(3, -1.0, 300.0)
    assert LoginGuard(1, 0.5, 0.5).is_locked("x", 0.0) is False


def test_missing_now_without_clock_raises():
    g = LoginGuard(3, 60.0, 300.0)
    with pytest.raises(ValueError):
        g.is_locked("u")
    with pytest.raises(ValueError):
        g.record_failure("u")


def test_success_clears_history_and_lock():
    g = LoginGuard(3, 60.0, 300.0)
    fail_times(g, "u", [0.0, 1.0])
    g.record_success("u", 2.0)
    fail_times(g, "u", [3.0, 4.0])
    assert g.is_locked("u", 4.0) is False
    g.record_failure("u", 5.0)
    assert g.is_locked("u", 5.0) is True
    g.record_success("u", 6.0)
    assert g.is_locked("u", 6.0) is False
    assert g.retry_after("u", 6.0) == 0.0


def test_users_are_independent_and_unknown_user_is_free():
    g = LoginGuard(1, 60.0, 300.0)
    g.record_failure("a", 0.0)
    assert g.is_locked("a", 0.0) is True
    assert g.is_locked("b", 0.0) is False
    assert g.retry_after("b", 0.0) == 0.0
    assert g.retry_after("nobody", 1e9) == 0.0
