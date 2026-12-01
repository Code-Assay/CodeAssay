import pytest

from src.solution import ExponentialBackoff, FixedBackoff, LinearBackoff, RetryPolicy


class Flaky:
    """Raises the queued exceptions in order, then returns the value."""

    def __init__(self, failures, value="ok"):
        self.failures = list(failures)
        self.value = value
        self.calls = 0

    def __call__(self):
        self.calls += 1
        if self.failures:
            raise self.failures.pop(0)
        return self.value


def test_execute_succeeds_after_failures_and_sleeps_between():
    slept = []
    fn = Flaky([ValueError("a"), ValueError("b")])
    policy = RetryPolicy(5, ExponentialBackoff(1, 2, cap=5))
    assert policy.execute(fn, slept.append) == "ok"
    assert fn.calls == 3
    assert slept == [1.0, 2.0]


def test_give_up_on_wins_over_retry_on():
    policy = RetryPolicy(5, FixedBackoff(0), retry_on=(Exception,), give_up_on=(KeyError,))
    assert policy.should_retry(1, KeyError("k")) is False
    assert policy.should_retry(1, ValueError("v")) is True
    slept = []
    fn = Flaky([KeyError("k")])
    with pytest.raises(KeyError):
        policy.execute(fn, slept.append)
    assert fn.calls == 1
    assert slept == []


def test_non_callable_fn_or_sleep_raises_type_error():
    policy = RetryPolicy(2, FixedBackoff(0))
    with pytest.raises(TypeError):
        policy.execute(42, lambda s: None)
    fn = Flaky([])
    with pytest.raises(TypeError):
        policy.execute(fn, "sleep")
    assert fn.calls == 0


def test_invalid_constructor_parameters():
    with pytest.raises(ValueError):
        RetryPolicy(0, FixedBackoff(0))
    with pytest.raises(TypeError):
        RetryPolicy(True, FixedBackoff(0))
    with pytest.raises(ValueError):
        FixedBackoff(-1)
    with pytest.raises(ValueError):
        ExponentialBackoff(1, 0.5, cap=5)
    with pytest.raises(ValueError):
        LinearBackoff(1, -0.1)
    with pytest.raises(TypeError):
        FixedBackoff("1")
    with pytest.raises(TypeError):
        ExponentialBackoff(1, True, cap=5)


def test_delay_rejects_bad_attempts():
    for backoff in (FixedBackoff(1), LinearBackoff(1, 1), ExponentialBackoff(1, 2, cap=5)):
        with pytest.raises(ValueError):
            backoff.delay(0)
        with pytest.raises(ValueError):
            backoff.delay(-1)
        with pytest.raises(TypeError):
            backoff.delay(True)
        with pytest.raises(TypeError):
            backoff.delay(1.0)


def test_default_retry_on_catches_any_exception():
    slept = []
    fn = Flaky([RuntimeError("r"), KeyError("k")], value=7)
    policy = RetryPolicy(3, FixedBackoff(0.25))
    assert policy.execute(fn, slept.append) == 7
    assert slept == [0.25, 0.25]
    assert policy.should_retry(1, OSError()) is True


def test_fractional_base_factor_and_cap_are_accepted():
    policy = ExponentialBackoff(0.5, 1.5, 0.9)
    assert policy.delay(1) == 0.5
    assert policy.delay(2) == 0.75
    assert policy.delay(3) == 0.9
    assert ExponentialBackoff(0, 1, 0).delay(4) == 0.0


def test_execute_honors_retry_on_for_base_exceptions():
    slept = []
    fn = Flaky([SystemExit(3)])
    policy = RetryPolicy(3, FixedBackoff(0.5), retry_on=(SystemExit,))
    assert policy.execute(fn, slept.append) == "ok"
    assert fn.calls == 2 and slept == [0.5]
    strict = Flaky([SystemExit(3)])
    with pytest.raises(SystemExit):
        RetryPolicy(3, FixedBackoff(0.5)).execute(strict, slept.append)
    assert strict.calls == 1 and slept == [0.5]
