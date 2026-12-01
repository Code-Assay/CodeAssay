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


def test_fixed_and_linear_delays():
    fixed = FixedBackoff(0.5)
    assert [fixed.delay(n) for n in (1, 2, 10)] == [0.5, 0.5, 0.5]
    linear = LinearBackoff(1, 2)
    assert [linear.delay(n) for n in (1, 2, 3)] == [1.0, 3.0, 5.0]
    assert isinstance(FixedBackoff(1).delay(1), float)
    assert LinearBackoff(0, 0).delay(4) == 0.0


def test_should_retry_attempt_boundaries():
    policy = RetryPolicy(3, FixedBackoff(0))
    exc = RuntimeError("x")
    assert policy.should_retry(1, exc) is True
    assert policy.should_retry(2, exc) is True
    assert policy.should_retry(3, exc) is False
    assert policy.should_retry(4, exc) is False


def test_execute_reraises_last_exception_after_max_attempts():
    slept = []
    fn = Flaky([ValueError("1"), ValueError("2"), ValueError("last"), ValueError("never")])
    policy = RetryPolicy(3, LinearBackoff(1, 1))
    with pytest.raises(ValueError) as info:
        policy.execute(fn, slept.append)
    assert str(info.value) == "last"
    assert fn.calls == 3
    assert slept == [1.0, 2.0]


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


def test_narrow_retry_on_raises_other_exceptions_immediately():
    slept = []
    fn = Flaky([KeyError("k"), ValueError("v")])
    policy = RetryPolicy(5, FixedBackoff(0), retry_on=(ValueError,))
    with pytest.raises(KeyError):
        policy.execute(fn, slept.append)
    assert fn.calls == 1
    assert slept == []
    assert policy.should_retry(1, ValueError("v")) is True


def test_backoff_without_delay_raises_type_error():
    with pytest.raises(TypeError):
        RetryPolicy(3, object())

    class Bad:
        delay = 5

    with pytest.raises(TypeError):
        RetryPolicy(3, Bad())
    with pytest.raises(TypeError):
        RetryPolicy(3, None)


def test_exponential_delay_stays_capped_for_very_large_attempts():
    assert ExponentialBackoff(1, 2, 5).delay(1025) == 5.0
    assert ExponentialBackoff(1, 2, 5).delay(100000) == 5.0
    assert ExponentialBackoff(0, 2, 5).delay(100000) == 0.0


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
