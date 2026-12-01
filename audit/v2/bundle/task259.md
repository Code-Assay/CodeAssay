# task259: Async Retry with Backoff

## Description

In src/solution.py implement class RetryResult and async function retry_async using only the Python standard library. RetryResult(value: Any, attempts_used: int, delays: list[float]) is a dataclass with those three fields in that order. async def retry_async(fn: Callable[[], Awaitable], attempts: int, base_delay: float, factor: float = 2.0, max_delay: float | None = None, jitter: Callable[[float], float] | None = None, retry_on: tuple[type, ...] = (Exception,), sleep=asyncio.sleep) -> RetryResult awaits fn() up to attempts times. When an attempt returns a value the function returns RetryResult(value, attempts_used, delays) where attempts_used counts every attempt made including the successful one and delays lists every delay that was slept, in order. When an attempt raises an exception that is an instance of a type in retry_on and it was not the last attempt, the delay for the i-th retry (i starting at 1) is base_delay * factor ** (i - 1), then capped to max_delay when max_delay is not None (the growth must be computed so that a capped delay never overflows, however many retries there are), then replaced by jitter(delay) when jitter is not None; the delay is appended to delays and the function awaits sleep(delay) before the next attempt. When the exception is not an instance of any type in retry_on it is raised at once with no sleep. When the last attempt fails with an exception in retry_on that exception is raised and no sleep happens after it. Validation happens before any attempt: attempts raises TypeError if it is not an int (bool is not accepted) and ValueError if attempts < 1; base_delay < 0 raises ValueError; factor < 1 raises ValueError. Waiting happens only through the injected sleep; the function never calls time.sleep. Example: with a fn that raises ValueError on its first two calls and then returns 'ok', and a recording sleep that appends each delay to a list and does not wait, await retry_async(fn, 5, 1.0, sleep=record) returns RetryResult('ok', 3, [1.0, 2.0]) and the list holds [1.0, 2.0], because the first retry waits base_delay * 2.0 ** 0 = 1.0 and the second waits 1.0 * 2.0 ** 1 = 2.0.

## Reference solution (src/solution.py)

```python
"""Async retry with exponential backoff, an optional cap and optional jitter."""

import asyncio
import dataclasses
from typing import Any


@dataclasses.dataclass
class RetryResult:
    value: Any
    attempts_used: int
    delays: list


async def retry_async(fn, attempts, base_delay, factor=2.0, max_delay=None,
                      jitter=None, retry_on=(Exception,), sleep=asyncio.sleep):
    if isinstance(attempts, bool) or not isinstance(attempts, int):
        raise TypeError("attempts must be an int")
    if attempts < 1:
        raise ValueError("attempts must be >= 1")
    if base_delay < 0:
        raise ValueError("base_delay must be >= 0")
    if factor < 1:
        raise ValueError("factor must be >= 1")
    delays = []
    raw = float(base_delay)  # base_delay * factor ** (i - 1), grown step by step so a cap
    for attempt in range(1, attempts + 1):  # keeps large attempt counts from overflowing
        try:
            value = await fn()
        except retry_on:
            if attempt == attempts:
                raise
            delay = raw
            if max_delay is not None:
                delay = min(delay, max_delay)
                raw = min(raw * factor, max_delay)
            else:
                raw = raw * factor
            if jitter is not None:
                delay = jitter(delay)
            delays.append(delay)
            await sleep(delay)
        else:
            return RetryResult(value, attempt, delays)
```

## Full test suite (tests/test_solution.py)

```python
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
```
