import pytest

from src.solution import CircuitBreaker


def _clock():
    return 0.0


def _fail():
    raise LookupError("nothing there")


def test_rule02_threshold_that_is_not_an_int_raises_type_error():
    """Rule 2: raises TypeError if failure_threshold is not an int"""
    with pytest.raises(TypeError):
        CircuitBreaker(1.5, 1.0, _clock)
    with pytest.raises(TypeError):
        CircuitBreaker(3.0, 1.0, _clock)
    with pytest.raises(TypeError):
        CircuitBreaker("3", 1.0, _clock)


def test_rule03_bool_threshold_raises_type_error():
    """Rule 3: (bool is not accepted)"""
    with pytest.raises(TypeError):
        CircuitBreaker(True, 2.5, _clock)


def test_rule04_threshold_below_one_raises_value_error():
    """Rule 4: ValueError if failure_threshold < 1"""
    with pytest.raises(ValueError):
        CircuitBreaker(0, 2.5, _clock)
    with pytest.raises(ValueError):
        CircuitBreaker(-7, 2.5, _clock)


def test_rule05_negative_recovery_seconds_raises_value_error():
    """Rule 5: ValueError if recovery_seconds < 0"""
    with pytest.raises(ValueError):
        CircuitBreaker(2, -1.0, _clock)
    with pytest.raises(ValueError):
        CircuitBreaker(2, -0.25, _clock)
    with pytest.raises(ValueError):
        CircuitBreaker(2, -3, _clock)


def test_rule11_caller_gets_the_exception_object_that_fn_raised():
    """Rule 11: unchanged"""
    cb = CircuitBreaker(5, 1.0, _clock)
    first = OSError(5, "disk gone")
    second = ValueError("bad value", 42)

    def raise_first():
        raise first

    def raise_second():
        raise second

    with pytest.raises(OSError) as info:
        cb.call(raise_first)
    assert info.value is first
    with pytest.raises(ValueError) as info:
        cb.call(raise_second)
    assert info.value is second


def test_rule15_success_in_closed_state_resets_the_count():
    """Rule 15: a success resets the count to 0"""
    cb = CircuitBreaker(2, 30.0, _clock)
    with pytest.raises(LookupError):
        cb.call(_fail)
    assert cb.call(str.upper, "ok") == "OK"
    with pytest.raises(LookupError):
        cb.call(_fail)
    assert cb.state == "closed"
    with pytest.raises(LookupError):
        cb.call(_fail)
    assert cb.state == "open"


def test_rule25_reset_returns_none():
    """Rule 25: reset() -> None"""
    cb = CircuitBreaker(1, 30.0, _clock)
    assert cb.reset() is None
    with pytest.raises(LookupError):
        cb.call(_fail)
    assert cb.reset() is None


def test_rule26_reset_closes_an_open_breaker():
    """Rule 26: closes the breaker"""
    cb = CircuitBreaker(1, 30.0, _clock)
    with pytest.raises(LookupError):
        cb.call(_fail)
    assert cb.state == "open"
    cb.reset()
    assert cb.state == "closed"
    assert cb.call(len, "xy") == 2


def test_rule27_reset_clears_the_failure_count():
    """Rule 27: and clears the count"""
    cb = CircuitBreaker(3, 30.0, _clock)
    for _ in range(2):
        with pytest.raises(LookupError):
            cb.call(_fail)
    cb.reset()
    for _ in range(2):
        with pytest.raises(LookupError):
            cb.call(_fail)
    assert cb.state == "closed"
    with pytest.raises(LookupError):
        cb.call(_fail)
    assert cb.state == "open"
