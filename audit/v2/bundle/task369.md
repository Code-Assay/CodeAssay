# task369: Login Throttle with Exponential Delay

## Description

Implement class LoginThrottle(base_delay: float = 1.0, factor: float = 2.0, max_delay: float = 300.0, ip_limit: int = 20, ip_window: float = 3600.0). base_delay, factor, max_delay, and ip_window must be finite positive int or float values (bool, NaN, and infinity are rejected) and ip_limit a positive int (bool excluded); otherwise ValueError. State is kept per (user, ip) pair and per ip. record_failure(user: str, ip: str, now: float) -> float appends the failure and returns the delay that now applies to the pair: 0.0 after the first failure, and otherwise min(max_delay, base_delay * factor ** (failures - 2)), computed so that a long failure history returns max_delay rather than overflowing, so the second failure yields base_delay; it also appends now to the ip's failure history. allowed(user, ip, now) -> bool returns False when now < last_failure_time + delay for the pair, and also False for every user from an ip that has ip_limit or more failures within the last ip_window seconds (failures with time > now - ip_window); otherwise True. record_success(user, ip) clears the pair's failure history only. delay_for(user, ip) -> float returns the current delay of the pair (0.0 when no failures). Times are plain floats passed by the caller; no clock is read. Empty user or ip raises ValueError. Example: with the defaults, record_failure returns 0.0, 1.0, 2.0, 4.0, 8.0 for five consecutive failures at time 0, allowed at time 7.9 after the fifth is False and at time 8.0 is True, and after twenty failures from one ip within an hour, allowed('other', ip, now) is False.

## Reference solution (src/solution.py)

```python
import math


class LoginThrottle:
    def __init__(self, base_delay: float = 1.0, factor: float = 2.0, max_delay: float = 300.0,
                 ip_limit: int = 20, ip_window: float = 3600.0) -> None:
        for value, name in ((base_delay, "base_delay"), (factor, "factor"), (max_delay, "max_delay"), (ip_window, "ip_window")):
            if (isinstance(value, bool) or not isinstance(value, (int, float))
                    or not math.isfinite(value) or value <= 0):
                raise ValueError(f"{name} must be a finite positive number")
        if isinstance(ip_limit, bool) or not isinstance(ip_limit, int) or ip_limit < 1:
            raise ValueError("ip_limit must be a positive int")
        self._base, self._factor, self._max = float(base_delay), float(factor), float(max_delay)
        self._ip_limit, self._ip_window = ip_limit, float(ip_window)
        self._pairs: dict = {}   # (user, ip) -> list of failure times
        self._ips: dict = {}     # ip -> list of failure times

    @staticmethod
    def _check(user, ip) -> None:
        if not isinstance(user, str) or not user or not isinstance(ip, str) or not ip:
            raise ValueError("user and ip must be non-empty str")

    def _delay(self, failures: int) -> float:
        if failures < 2:
            return 0.0
        try:
            grown = self._base * self._factor ** (failures - 2)
        except OverflowError:
            grown = math.inf
        return min(self._max, grown)

    def record_failure(self, user: str, ip: str, now: float) -> float:
        self._check(user, ip)
        times = self._pairs.setdefault((user, ip), [])
        times.append(now)
        self._ips.setdefault(ip, []).append(now)
        return self._delay(len(times))

    def delay_for(self, user: str, ip: str) -> float:
        self._check(user, ip)
        return self._delay(len(self._pairs.get((user, ip), [])))

    def allowed(self, user: str, ip: str, now: float) -> bool:
        self._check(user, ip)
        recent = [t for t in self._ips.get(ip, []) if t > now - self._ip_window]
        if len(recent) >= self._ip_limit:
            return False
        times = self._pairs.get((user, ip), [])
        if times and now < times[-1] + self._delay(len(times)):
            return False
        return True

    def record_success(self, user: str, ip: str) -> None:
        self._check(user, ip)
        self._pairs.pop((user, ip), None)
```

## Full test suite (tests/test_solution.py)

```python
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
```
