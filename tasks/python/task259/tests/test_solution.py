import asyncio

import pytest

from src.solution import RetryResult, retry_async


def make_fn(failures, exc_type=ValueError, value="ok"):
    """Return (fn, calls) where fn raises exc_type for the first `failures` calls."""
    calls = []

    async def fn():
        calls.append(1)
        if len(calls) <= failures:
            raise exc_type("fail %d" % len(calls))
        return value

    return fn, calls


def make_sleep():
    slept = []

    async def sleep(delay):
        slept.append(delay)

    return sleep, slept


def test_example_from_description():
    fn, calls = make_fn(2)
    sleep, slept = make_sleep()
    result = asyncio.run(retry_async(fn, 5, 1.0, sleep=sleep))
    assert result == RetryResult("ok", 3, [1.0, 2.0])
    assert result.value == "ok"
    assert result.attempts_used == 3
    assert result.delays == [1.0, 2.0]
    assert slept == [1.0, 2.0]
    assert len(calls) == 3


def test_max_delay_caps_growth():
    fn, calls = make_fn(4)
    sleep, slept = make_sleep()
    result = asyncio.run(retry_async(fn, 6, 1.0, factor=3.0, max_delay=5.0, sleep=sleep))
    assert result.value == "ok"
    assert result.attempts_used == 5
    assert result.delays == [1.0, 3.0, 5.0, 5.0]
    assert slept == [1.0, 3.0, 5.0, 5.0]
    assert len(calls) == 5


def test_single_attempt_never_sleeps():
    fn, calls = make_fn(1)
    sleep, slept = make_sleep()
    with pytest.raises(ValueError):
        asyncio.run(retry_async(fn, 1, 1.0, sleep=sleep))
    assert slept == []
    assert len(calls) == 1
    ok, calls2 = make_fn(0, value=7)
    result = asyncio.run(retry_async(ok, 1, 1.0, sleep=sleep))
    assert result == RetryResult(7, 1, [])
    assert slept == []
    assert len(calls2) == 1


def test_attempts_below_one_or_bool_raises_before_calling_fn():
    fn, calls = make_fn(0)
    sleep, slept = make_sleep()
    with pytest.raises(ValueError):
        asyncio.run(retry_async(fn, 0, 1.0, sleep=sleep))
    with pytest.raises(ValueError):
        asyncio.run(retry_async(fn, -2, 1.0, sleep=sleep))
    with pytest.raises(TypeError):
        asyncio.run(retry_async(fn, True, 1.0, sleep=sleep))
    with pytest.raises(TypeError):
        asyncio.run(retry_async(fn, 2.0, 1.0, sleep=sleep))
    assert calls == []
    assert slept == []


def test_exception_outside_retry_on_is_raised_immediately():
    fn, calls = make_fn(3, exc_type=ValueError)
    sleep, slept = make_sleep()
    with pytest.raises(ValueError):
        asyncio.run(retry_async(fn, 5, 1.0, retry_on=(KeyError,), sleep=sleep))
    assert len(calls) == 1
    assert slept == []


def test_jitter_applies_after_cap_and_factor_one_is_allowed():
    fn, calls = make_fn(2)
    sleep, slept = make_sleep()
    seen = []

    def jitter(delay):
        seen.append(delay)
        return delay / 2

    result = asyncio.run(retry_async(fn, 4, 4.0, factor=1.0, max_delay=3.0,
                                     jitter=jitter, sleep=sleep))
    assert seen == [3.0, 3.0]
    assert result.delays == [1.5, 1.5]
    assert slept == [1.5, 1.5]
    assert result.attempts_used == 3


def test_last_failure_is_raised_after_exhausting_attempts():
    errors = []

    async def fn():
        err = ValueError("attempt %d" % (len(errors) + 1))
        errors.append(err)
        raise err

    sleep, slept = make_sleep()
    with pytest.raises(ValueError) as info:
        asyncio.run(retry_async(fn, 3, 0.5, sleep=sleep))
    assert info.value is errors[-1]
    assert len(errors) == 3
    assert slept == [0.5, 1.0]


def test_base_delay_negative_raises_and_zero_is_allowed():
    fn, calls = make_fn(2)
    sleep, slept = make_sleep()
    with pytest.raises(ValueError):
        asyncio.run(retry_async(fn, 3, -0.001, sleep=sleep))
    with pytest.raises(ValueError):
        asyncio.run(retry_async(fn, 3, -1, sleep=sleep))
    assert calls == []
    result = asyncio.run(retry_async(fn, 3, 0, sleep=sleep))
    assert result.value == "ok"
    assert result.delays == [0, 0]
    assert slept == [0, 0]


def test_default_factor_and_retry_on_catch_any_exception():
    fn, calls = make_fn(3, exc_type=KeyError)
    sleep, slept = make_sleep()
    result = asyncio.run(retry_async(fn, 4, 0.5, sleep=sleep))
    assert result.value == "ok"
    assert result.attempts_used == 4
    assert result.delays == [0.5, 1.0, 2.0]
    assert slept == [0.5, 1.0, 2.0]


def test_factor_below_one_raises_before_calling_fn():
    fn, calls = make_fn(0)
    sleep, slept = make_sleep()
    with pytest.raises(ValueError):
        asyncio.run(retry_async(fn, 3, 1.0, factor=0.999, sleep=sleep))
    with pytest.raises(ValueError):
        asyncio.run(retry_async(fn, 3, 1.0, factor=0, sleep=sleep))
    assert calls == []
    assert slept == []
    result = asyncio.run(retry_async(fn, 3, 1.0, factor=1, sleep=sleep))
    assert result == RetryResult("ok", 1, [])


def test_retry_on_matches_subclasses():
    fn, calls = make_fn(2, exc_type=KeyError, value=[1, 2])
    sleep, slept = make_sleep()
    result = asyncio.run(retry_async(fn, 3, 2.0, retry_on=(LookupError,), sleep=sleep))
    assert result.value == [1, 2]
    assert result.attempts_used == 3
    assert result.delays == [2.0, 4.0]
    assert slept == [2.0, 4.0]
    assert len(calls) == 3


def test_default_sleep_is_asyncio_sleep():
    fn, calls = make_fn(2)
    result = asyncio.run(retry_async(fn, 3, 0.0))
    assert result == RetryResult("ok", 3, [0.0, 0.0])
    assert len(calls) == 3


def test_capped_delay_survives_thousands_of_retries():
    async def scenario():
        calls = 0

        async def fn():
            nonlocal calls
            calls += 1
            if calls < 1500:
                raise ValueError("again")
            return "ok"

        slept = []

        async def sleep(d):
            slept.append(d)

        result = await retry_async(fn, 2000, 1.0, factor=2.0, max_delay=5.0, sleep=sleep)
        assert result.value == "ok" and result.attempts_used == 1500
        assert slept[:3] == [1.0, 2.0, 4.0] and all(d == 5.0 for d in slept[3:])
        assert len(slept) == 1499
    asyncio.run(scenario())
