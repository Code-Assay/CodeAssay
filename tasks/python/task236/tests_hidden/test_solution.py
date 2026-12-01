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


def test_window_boundary_inclusive():
    g = LoginGuard(3, 10.0, 100.0)
    fail_times(g, "u", [0.0, 5.0, 10.0])
    assert g.is_locked("u", 10.0) is True
    h = LoginGuard(3, 10.0, 100.0)
    fail_times(h, "u", [0.0, 5.0, 10.1])
    assert h.is_locked("u", 10.1) is False
    h.record_failure("u", 12.0)
    assert h.is_locked("u", 12.0) is True


def test_lockout_boundaries_and_retry_after():
    g = LoginGuard(2, 60.0, 30.0)
    fail_times(g, "u", [100.0, 110.0])
    assert g.is_locked("u", 139.9) is True
    assert g.retry_after("u", 139.9) == pytest.approx(0.1)
    assert g.is_locked("u", 140.0) is False
    assert g.retry_after("u", 140.0) == 0.0
    assert g.is_locked("u", 140.1) is False
    assert g.retry_after("u", 110.0) == 30.0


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


def test_injected_clock_is_used_when_now_is_none():
    times = iter([0.0, 1.0, 2.0, 2.0, 2.5])
    g = LoginGuard(3, 60.0, 10.0, clock=lambda: next(times))
    g.record_failure("u")
    g.record_failure("u")
    g.record_failure("u")
    assert g.is_locked("u") is True
    assert g.retry_after("u") == pytest.approx(9.5)


def test_old_failures_fall_out_of_window():
    g = LoginGuard(3, 10.0, 100.0)
    fail_times(g, "u", [0.0, 1.0, 50.0, 51.0])
    assert g.is_locked("u", 51.0) is False
    g.record_failure("u", 52.0)
    assert g.is_locked("u", 52.0) is True
