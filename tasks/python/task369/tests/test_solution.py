import pytest

from src.solution import LoginThrottle


def test_worked_example():
    t = LoginThrottle()
    assert [t.record_failure("u", "ip", 0.0) for _ in range(5)] == [0.0, 1.0, 2.0, 4.0, 8.0]
    assert t.allowed("u", "ip", 7.9) is False
    assert t.allowed("u", "ip", 8.0) is True
    for _ in range(20):
        t.record_failure("victim", "1.2.3.4", 100.0)
    assert t.allowed("other", "1.2.3.4", 200.0) is False


def test_no_failures_means_allowed_and_zero_delay():
    t = LoginThrottle()
    assert t.allowed("u", "ip", 0.0) is True
    assert t.delay_for("u", "ip") == 0.0


def test_invalid_parameters_and_names():
    for kwargs in ({"base_delay": 0}, {"factor": -1}, {"max_delay": True}, {"ip_limit": 0}, {"ip_limit": 2.5}, {"ip_window": 0}):
        with pytest.raises(ValueError):
            LoginThrottle(**kwargs)
    t = LoginThrottle()
    with pytest.raises(ValueError):
        t.record_failure("", "ip", 0.0)
    with pytest.raises(ValueError):
        t.allowed("u", "", 0.0)


def test_delay_is_capped_at_max_delay():
    t = LoginThrottle(base_delay=1.0, factor=10.0, max_delay=50.0)
    delays = [t.record_failure("u", "ip", 0.0) for _ in range(5)]
    assert delays == [0.0, 1.0, 10.0, 50.0, 50.0]


def test_success_clears_only_the_pair():
    t = LoginThrottle()
    for _ in range(3):
        t.record_failure("u", "ip", 0.0)
        t.record_failure("v", "ip", 0.0)
    t.record_success("u", "ip")
    assert t.delay_for("u", "ip") == 0.0 and t.allowed("u", "ip", 0.0) is True
    assert t.delay_for("v", "ip") == 2.0 and t.allowed("v", "ip", 1.0) is False


def test_ip_limit_boundary_and_window_expiry():
    t = LoginThrottle(ip_limit=3, ip_window=100.0)
    for i in range(2):
        t.record_failure(f"u{i}", "ip", 0.0)
    assert t.allowed("x", "ip", 10.0) is True
    t.record_failure("u2", "ip", 0.0)
    assert t.allowed("x", "ip", 10.0) is False
    assert t.allowed("x", "ip", 99.9) is False
    assert t.allowed("x", "ip", 100.0) is True


def test_pairs_are_independent_across_ips():
    t = LoginThrottle()
    for _ in range(4):
        t.record_failure("u", "ip1", 0.0)
    assert t.allowed("u", "ip2", 0.0) is True
    assert t.allowed("u", "ip1", 3.9) is False


def test_delay_measured_from_last_failure():
    t = LoginThrottle()
    t.record_failure("u", "ip", 0.0)
    t.record_failure("u", "ip", 10.0)
    assert t.allowed("u", "ip", 10.5) is False
    assert t.allowed("u", "ip", 11.0) is True


def test_success_does_not_reset_ip_history():
    t = LoginThrottle(ip_limit=2, ip_window=100.0)
    t.record_failure("a", "ip", 0.0)
    t.record_failure("a", "ip", 0.0)
    t.record_success("a", "ip")
    assert t.allowed("a", "ip", 1.0) is False


def test_fractional_and_custom_base():
    t = LoginThrottle(base_delay=0.5, factor=3.0)
    assert [t.record_failure("u", "ip", 0.0) for _ in range(4)] == [0.0, 0.5, 1.5, 4.5]
    assert t.delay_for("u", "ip") == 4.5


def test_success_on_unknown_pair_is_harmless():
    t = LoginThrottle()
    t.record_success("nobody", "nowhere")
    assert t.allowed("nobody", "nowhere", 0.0) is True


def test_default_caps_and_ip_window():
    t = LoginThrottle()
    delays = [t.record_failure("u", "ip", 0.0) for _ in range(11)]
    assert delays[-1] == 300.0
    for _ in range(20):
        t.record_failure("victim", "1.2.3.4", 100.0)
    assert t.allowed("other", "1.2.3.4", 3699.5) is False
    assert t.allowed("other", "1.2.3.4", 3700.5) is True


def test_ip_limit_one_and_delay_counted_from_the_last_failure():
    LoginThrottle(ip_limit=1)
    t = LoginThrottle()
    for now in (0.0, 1.0, 3.0):
        t.record_failure("u", "ip", now)
    assert t.allowed("u", "ip", 4.9) is False
    assert t.allowed("u", "ip", 5.0) is True


def test_long_failure_history_caps_instead_of_overflowing_and_nan_is_rejected():
    t = LoginThrottle(ip_limit=10000)
    delays = [t.record_failure("u", "ip", 0.0) for _ in range(1100)]
    assert delays[-1] == 300.0 and t.delay_for("u", "ip") == 300.0
    assert t.allowed("u", "ip", 299.9) is False and t.allowed("u", "ip", 300.0) is True
    for bad in (float("nan"), float("inf")):
        with pytest.raises(ValueError):
            LoginThrottle(base_delay=bad)
        with pytest.raises(ValueError):
            LoginThrottle(ip_window=bad)
