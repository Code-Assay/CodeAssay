from decimal import Decimal
from fractions import Fraction

import pytest

from src.solution import ExponentialBackoff, FixedBackoff, LinearBackoff, RetryPolicy


def strategies():
    return (FixedBackoff(2), LinearBackoff(0.5, 3), ExponentialBackoff(2, 3, 50))


def test_rule01_delay_rejects_an_attempt_that_is_not_an_int():
    """Rule 1: attempt must be an int [...] (TypeError)"""
    for backoff in strategies():
        for attempt in (2.0, "2", None):
            with pytest.raises(TypeError):
                backoff.delay(attempt)


def test_rule02_delay_rejects_a_bool_attempt():
    """Rule 2: attempt must be [...] not bool (TypeError)"""
    for backoff in strategies():
        with pytest.raises(TypeError):
            backoff.delay(True)


def test_rule03_delay_rejects_an_attempt_below_one():
    """Rule 3: and must be >= 1 (ValueError)"""
    for backoff in strategies():
        for attempt in (0, -7):
            with pytest.raises(ValueError):
                backoff.delay(attempt)


def test_rule10_constructor_parameters_must_be_int_or_float():
    """Rule 10: Constructor parameters must be int or float [...] (TypeError)"""
    for bad in (Fraction(3, 2), Decimal("2.5"), "2", None):
        with pytest.raises(TypeError):
            FixedBackoff(bad)
        with pytest.raises(TypeError):
            LinearBackoff(1, bad)
        with pytest.raises(TypeError):
            ExponentialBackoff(1, bad, 5)


def test_rule11_constructor_parameters_must_not_be_bool():
    """Rule 11: Constructor parameters must be [...] not bool (TypeError)"""
    with pytest.raises(TypeError):
        FixedBackoff(True)
    with pytest.raises(TypeError):
        FixedBackoff(False)
    with pytest.raises(TypeError):
        LinearBackoff(True, 1)
    with pytest.raises(TypeError):
        LinearBackoff(1, True)
    with pytest.raises(TypeError):
        ExponentialBackoff(True, 2, 5)
    with pytest.raises(TypeError):
        ExponentialBackoff(1, 2, True)


def test_rule14_negative_seconds_base_step_or_cap_raise_value_error():
    """Rule 14: seconds, base, step, and cap must be >= 0 [...] else ValueError"""
    with pytest.raises(ValueError):
        FixedBackoff(-0.001)
    with pytest.raises(ValueError):
        LinearBackoff(-2, 1)
    with pytest.raises(ValueError):
        LinearBackoff(0, -3)
    with pytest.raises(ValueError):
        ExponentialBackoff(-1, 2, 5)
    with pytest.raises(ValueError):
        ExponentialBackoff(1, 2, -5)


def test_rule15_factor_below_one_raises_value_error():
    """Rule 15: and factor must be >= 1, else ValueError"""
    for factor in (0.99, 0, -2):
        with pytest.raises(ValueError):
            ExponentialBackoff(1, factor, 10)


def test_rule16_max_attempts_must_be_an_int():
    """Rule 16: requires max_attempts to be an int [...] (TypeError)"""
    for bad in (2.0, "3", None):
        with pytest.raises(TypeError):
            RetryPolicy(bad, FixedBackoff(0))


def test_rule17_max_attempts_must_not_be_bool():
    """Rule 17: requires max_attempts to be [...] not bool (TypeError)"""
    with pytest.raises(TypeError):
        RetryPolicy(True, LinearBackoff(1, 1))


def test_rule18_max_attempts_below_one_raises_value_error():
    """Rule 18: that is >= 1 (ValueError)"""
    with pytest.raises(ValueError):
        RetryPolicy(0, LinearBackoff(1, 1))
    with pytest.raises(ValueError):
        RetryPolicy(-4, FixedBackoff(1))


def test_rule21_exception_of_a_give_up_on_type_is_not_retried():
    """Rule 21: when exc is an instance of any give_up_on type"""
    policy = RetryPolicy(4, FixedBackoff(1), retry_on=(Exception,), give_up_on=(LookupError, TimeoutError))
    assert policy.should_retry(1, TimeoutError()) is False
    assert policy.should_retry(2, LookupError("x")) is False
    assert policy.should_retry(1, IndexError("i")) is False


def test_rule25_base_exception_from_fn_is_retried_when_should_retry_is_true():
    """Rule 25: when fn raises any BaseException"""
    calls = []

    def fn():
        calls.append(len(calls) + 1)
        if len(calls) < 3:
            raise GeneratorExit("not a subclass of Exception")
        return "done"

    policy = RetryPolicy(5, FixedBackoff(2), retry_on=(GeneratorExit,))
    assert policy.execute(fn, lambda seconds: None) == "done"
    assert calls == [1, 2, 3]


def test_rule29_non_callable_fn_raises_type_error_before_any_call():
    """Rule 29: A non-callable fn [...] raises TypeError before any call"""
    slept = []
    policy = RetryPolicy(4, FixedBackoff(1))
    for bad in (None, "fn", 3.5):
        with pytest.raises(TypeError):
            policy.execute(bad, slept.append)
    assert slept == []


def test_rule30_non_callable_sleep_raises_type_error_before_any_call():
    """Rule 30: A non-callable [...] sleep raises TypeError before any call"""
    calls = []

    def succeeds():
        calls.append("succeeds")
        return "value"

    def fails():
        calls.append("fails")
        raise ValueError("no")

    policy = RetryPolicy(3, LinearBackoff(1, 1))
    for bad in (None, 0.5, [1]):
        with pytest.raises(TypeError):
            policy.execute(succeeds, bad)
        with pytest.raises(TypeError):
            policy.execute(fails, bad)
    assert calls == []
