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


def test_worked_example():
    backoff = ExponentialBackoff(1, 2, cap=5)
    assert [backoff.delay(n) for n in range(1, 6)] == [1.0, 2.0, 4.0, 5.0, 5.0]
    assert all(isinstance(backoff.delay(n), float) for n in range(1, 6))


def test_execute_succeeds_after_failures_and_sleeps_between():
    slept = []
    fn = Flaky([ValueError("a"), ValueError("b")])
    policy = RetryPolicy(5, ExponentialBackoff(1, 2, cap=5))
    assert policy.execute(fn, slept.append) == "ok"
    assert fn.calls == 3
    assert slept == [1.0, 2.0]


def test_fixed_and_linear_delays():
    fixed = FixedBackoff(0.5)
    assert [fixed.delay(n) for n in (1, 2, 10)] == [0.5, 0.5, 0.5]
    linear = LinearBackoff(1, 2)
    assert [linear.delay(n) for n in (1, 2, 3)] == [1.0, 3.0, 5.0]
    assert isinstance(FixedBackoff(1).delay(1), float)
    assert LinearBackoff(0, 0).delay(4) == 0.0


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


def test_should_retry_attempt_boundaries():
    policy = RetryPolicy(3, FixedBackoff(0))
    exc = RuntimeError("x")
    assert policy.should_retry(1, exc) is True
    assert policy.should_retry(2, exc) is True
    assert policy.should_retry(3, exc) is False
    assert policy.should_retry(4, exc) is False


def test_non_callable_fn_or_sleep_raises_type_error():
    policy = RetryPolicy(2, FixedBackoff(0))
    with pytest.raises(TypeError):
        policy.execute(42, lambda s: None)
    fn = Flaky([])
    with pytest.raises(TypeError):
        policy.execute(fn, "sleep")
    assert fn.calls == 0


def test_execute_reraises_last_exception_after_max_attempts():
    slept = []
    fn = Flaky([ValueError("1"), ValueError("2"), ValueError("last"), ValueError("never")])
    policy = RetryPolicy(3, LinearBackoff(1, 1))
    with pytest.raises(ValueError) as info:
        policy.execute(fn, slept.append)
    assert str(info.value) == "last"
    assert fn.calls == 3
    assert slept == [1.0, 2.0]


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


def test_single_attempt_policy_never_sleeps():
    slept = []
    fn = Flaky([ValueError("x")])
    policy = RetryPolicy(1, FixedBackoff(1))
    with pytest.raises(ValueError):
        policy.execute(fn, slept.append)
    assert fn.calls == 1
    assert slept == []
    ok = Flaky([])
    assert policy.execute(ok, slept.append) == "ok"
    assert slept == []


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


def test_narrow_retry_on_raises_other_exceptions_immediately():
    slept = []
    fn = Flaky([KeyError("k"), ValueError("v")])
    policy = RetryPolicy(5, FixedBackoff(0), retry_on=(ValueError,))
    with pytest.raises(KeyError):
        policy.execute(fn, slept.append)
    assert fn.calls == 1
    assert slept == []
    assert policy.should_retry(1, ValueError("v")) is True


def test_default_retry_on_catches_any_exception():
    slept = []
    fn = Flaky([RuntimeError("r"), KeyError("k")], value=7)
    policy = RetryPolicy(3, FixedBackoff(0.25))
    assert policy.execute(fn, slept.append) == 7
    assert slept == [0.25, 0.25]
    assert policy.should_retry(1, OSError()) is True


def test_backoff_without_delay_raises_type_error():
    with pytest.raises(TypeError):
        RetryPolicy(3, object())

    class Bad:
        delay = 5

    with pytest.raises(TypeError):
        RetryPolicy(3, Bad())
    with pytest.raises(TypeError):
        RetryPolicy(3, None)


def test_fractional_base_factor_and_cap_are_accepted():
    policy = ExponentialBackoff(0.5, 1.5, 0.9)
    assert policy.delay(1) == 0.5
    assert policy.delay(2) == 0.75
    assert policy.delay(3) == 0.9
    assert ExponentialBackoff(0, 1, 0).delay(4) == 0.0


def test_exponential_delay_stays_capped_for_very_large_attempts():
    assert ExponentialBackoff(1, 2, 5).delay(1025) == 5.0
    assert ExponentialBackoff(1, 2, 5).delay(100000) == 5.0
    assert ExponentialBackoff(0, 2, 5).delay(100000) == 0.0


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


def test_non_finite_constructor_parameters_raise_value_error():
    nan = float("nan")
    inf = float("inf")
    with pytest.raises(ValueError):
        FixedBackoff(nan)
    with pytest.raises(ValueError):
        LinearBackoff(1, inf)
    with pytest.raises(ValueError):
        ExponentialBackoff(1, nan, cap=5)
    with pytest.raises(ValueError):
        ExponentialBackoff(1, 2, cap=inf)
