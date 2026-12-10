import pytest

from src.solution import LoginThrottle


def test_rule02_parameter_that_is_no_number_is_rejected():
    """Rule 2: must be [...] int or float values"""
    with pytest.raises(ValueError):
        LoginThrottle(base_delay="1.0")
    with pytest.raises(ValueError):
        LoginThrottle(ip_window=None)


def test_rule04_nan_is_rejected():
    """Rule 4: NaN"""
    with pytest.raises(ValueError):
        LoginThrottle(factor=float("nan"))
    with pytest.raises(ValueError):
        LoginThrottle(max_delay=float("nan"))


def test_rule05_infinity_is_rejected():
    """Rule 5: and infinity are rejected"""
    with pytest.raises(ValueError):
        LoginThrottle(factor=float("inf"))
    with pytest.raises(ValueError):
        LoginThrottle(max_delay=float("inf"))


def test_rule08_bool_ip_limit_is_rejected():
    """Rule 8: (bool excluded)"""
    with pytest.raises(ValueError):
        LoginThrottle(ip_limit=True)


def test_rule14_delay_does_not_exceed_max_delay():
    """Rule 14: min(max_delay,"""
    # without the limit the fifth failure would give 2.0 * 3.0 ** 3 = 54.0
    t = LoginThrottle(base_delay=2.0, factor=3.0, max_delay=20.0)
    delays = [t.record_failure("user", "10.1.1.1", 0.0) for _ in range(6)]
    assert delays[4] == 20.0
    assert delays[5] == 20.0


def test_rule15_long_history_returns_max_delay():
    """Rule 15: computed so that a long failure history returns max_delay rather than overflowing"""
    t = LoginThrottle(base_delay=2.0, factor=10.0, max_delay=60.0)
    delays = [t.record_failure("user", "10.1.1.1", 0.0) for _ in range(400)]
    assert delays[-1] == 60.0
    assert t.delay_for("user", "10.1.1.1") == 60.0


def test_rule19_ip_failures_count_only_inside_the_window():
    """Rule 19: within the last ip_window seconds (failures with time > now - ip_window)"""
    t = LoginThrottle(ip_limit=2, ip_window=50.0)
    t.record_failure("a", "10.0.0.1", 10.0)
    t.record_failure("b", "10.0.0.1", 30.0)
    assert t.allowed("c", "10.0.0.1", 59.5) is False
    # at 60.0 the failure at 10.0 has left the window: 10.0 > 60.0 - 50.0 does not hold
    assert t.allowed("c", "10.0.0.1", 60.0) is True
    assert t.allowed("c", "10.0.0.1", 79.5) is True
