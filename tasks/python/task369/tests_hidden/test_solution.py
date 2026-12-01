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


def test_invalid_parameters_and_names():
    for kwargs in ({"base_delay": 0}, {"factor": -1}, {"max_delay": True}, {"ip_limit": 0}, {"ip_limit": 2.5}, {"ip_window": 0}):
        with pytest.raises(ValueError):
            LoginThrottle(**kwargs)
    t = LoginThrottle()
    with pytest.raises(ValueError):
        t.record_failure("", "ip", 0.0)
    with pytest.raises(ValueError):
        t.allowed("u", "", 0.0)


def test_success_clears_only_the_pair():
    t = LoginThrottle()
    for _ in range(3):
        t.record_failure("u", "ip", 0.0)
        t.record_failure("v", "ip", 0.0)
    t.record_success("u", "ip")
    assert t.delay_for("u", "ip") == 0.0 and t.allowed("u", "ip", 0.0) is True
    assert t.delay_for("v", "ip") == 2.0 and t.allowed("v", "ip", 1.0) is False


def test_pairs_are_independent_across_ips():
    t = LoginThrottle()
    for _ in range(4):
        t.record_failure("u", "ip1", 0.0)
    assert t.allowed("u", "ip2", 0.0) is True
    assert t.allowed("u", "ip1", 3.9) is False


def test_success_does_not_reset_ip_history():
    t = LoginThrottle(ip_limit=2, ip_window=100.0)
    t.record_failure("a", "ip", 0.0)
    t.record_failure("a", "ip", 0.0)
    t.record_success("a", "ip")
    assert t.allowed("a", "ip", 1.0) is False


def test_success_on_unknown_pair_is_harmless():
    t = LoginThrottle()
    t.record_success("nobody", "nowhere")
    assert t.allowed("nobody", "nowhere", 0.0) is True


def test_ip_limit_one_and_delay_counted_from_the_last_failure():
    LoginThrottle(ip_limit=1)
    t = LoginThrottle()
    for now in (0.0, 1.0, 3.0):
        t.record_failure("u", "ip", now)
    assert t.allowed("u", "ip", 4.9) is False
    assert t.allowed("u", "ip", 5.0) is True
