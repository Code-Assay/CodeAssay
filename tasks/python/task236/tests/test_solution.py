import pytest

from src.solution import LoginGuard


def fail_times(guard, user, times):
    for t in times:
        guard.record_failure(user, t)


def test_example_from_description():
    g = LoginGuard(3, 60.0, 300.0)
    g.record_failure("bob", 0.0)
    g.record_failure("bob", 10.0)
    assert g.is_locked("bob", 10.0) is False
    g.record_failure("bob", 20.0)
    assert g.is_locked("bob", 319.9) is True
    assert g.is_locked("bob", 320.0) is False
    assert g.retry_after("bob", 100.0) == 220.0


def test_below_threshold_is_not_locked():
    g = LoginGuard(3, 60.0, 300.0)
    fail_times(g, "amy", [1.0, 2.0])
    assert g.is_locked("amy", 2.0) is False
    assert g.retry_after("amy", 2.0) == 0.0
    g.record_failure("amy", 3.0)
    assert g.is_locked("amy", 3.0) is True


def test_window_boundary_inclusive():
    g = LoginGuard(3, 10.0, 100.0)
    fail_times(g, "u", [0.0, 5.0, 10.0])
    assert g.is_locked("u", 10.0) is True
    h = LoginGuard(3, 10.0, 100.0)
    fail_times(h, "u", [0.0, 5.0, 10.1])
    assert h.is_locked("u", 10.1) is False
    h.record_failure("u", 12.0)
    assert h.is_locked("u", 12.0) is True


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


def test_lockout_boundaries_and_retry_after():
    g = LoginGuard(2, 60.0, 30.0)
    fail_times(g, "u", [100.0, 110.0])
    assert g.is_locked("u", 139.9) is True
    assert g.retry_after("u", 139.9) == pytest.approx(0.1)
    assert g.is_locked("u", 140.0) is False
    assert g.retry_after("u", 140.0) == 0.0
    assert g.is_locked("u", 140.1) is False
    assert g.retry_after("u", 110.0) == 30.0


def test_missing_now_without_clock_raises():
    g = LoginGuard(3, 60.0, 300.0)
    with pytest.raises(ValueError):
        g.is_locked("u")
    with pytest.raises(ValueError):
        g.record_failure("u")


def test_failures_during_lockout_do_not_extend_it():
    g = LoginGuard(2, 60.0, 30.0)
    fail_times(g, "u", [0.0, 1.0])
    g.record_failure("u", 20.0)
    g.record_failure("u", 29.0)
    assert g.retry_after("u", 29.0) == pytest.approx(2.0)
    assert g.is_locked("u", 31.0) is False
    g.record_failure("u", 31.0)
    assert g.is_locked("u", 31.0) is False
    g.record_failure("u", 32.0)
    assert g.is_locked("u", 32.0) is True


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


def test_injected_clock_is_used_when_now_is_none():
    times = iter([0.0, 1.0, 2.0, 2.0, 2.5])
    g = LoginGuard(3, 60.0, 10.0, clock=lambda: next(times))
    g.record_failure("u")
    g.record_failure("u")
    g.record_failure("u")
    assert g.is_locked("u") is True
    assert g.retry_after("u") == pytest.approx(9.5)


def test_users_are_independent_and_unknown_user_is_free():
    g = LoginGuard(1, 60.0, 300.0)
    g.record_failure("a", 0.0)
    assert g.is_locked("a", 0.0) is True
    assert g.is_locked("b", 0.0) is False
    assert g.retry_after("b", 0.0) == 0.0
    assert g.retry_after("nobody", 1e9) == 0.0


def test_old_failures_fall_out_of_window():
    g = LoginGuard(3, 10.0, 100.0)
    fail_times(g, "u", [0.0, 1.0, 50.0, 51.0])
    assert g.is_locked("u", 51.0) is False
    g.record_failure("u", 52.0)
    assert g.is_locked("u", 52.0) is True
