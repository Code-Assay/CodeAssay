import asyncio

import pytest

from src.solution import retry_async


def _failing(failures, value="done"):
    """Return (fn, calls); fn raises ValueError on its first `failures` calls."""
    calls = []

    async def fn():
        calls.append(1)
        if len(calls) <= failures:
            raise ValueError("failure %d" % len(calls))
        return value

    return fn, calls


def _recorder():
    slept = []

    async def sleep(delay):
        slept.append(delay)

    return sleep, slept


def test_rule12_jitter_replaces_each_delay():
    """Rule 12: then replaced by jitter(delay) when jitter is not None"""
    fn, calls = _failing(3)
    sleep, slept = _recorder()
    result = asyncio.run(retry_async(fn, 5, 2.0, factor=3.0, jitter=lambda d: d * 0.5 + 0.25, sleep=sleep))
    assert result.delays == [1.25, 3.25, 9.25]
    assert slept == [1.25, 3.25, 9.25]


def test_rule13_cap_is_applied_before_jitter():
    """Rule 13: then capped to max_delay [...] then replaced by jitter(delay)"""
    fn, calls = _failing(4)
    sleep, slept = _recorder()
    seen = []

    def jitter(delay):
        seen.append(delay)
        return delay + 10.0

    result = asyncio.run(retry_async(fn, 6, 1.0, factor=2.0, max_delay=3.0, jitter=jitter, sleep=sleep))
    assert seen == [1.0, 2.0, 3.0, 3.0]
    assert result.delays == [11.0, 12.0, 13.0, 13.0]
    assert slept == [11.0, 12.0, 13.0, 13.0]


def test_rule19_no_attempt_is_made_when_validation_fails():
    """Rule 19: Validation happens before any attempt"""
    fn, calls = _failing(0)
    sleep, slept = _recorder()
    for attempts, base_delay, factor in ((0, 0.5, 2.0), ("4", 0.5, 2.0), (3, -2.0, 2.0), (3, 0.5, 0.5)):
        try:
            asyncio.run(retry_async(fn, attempts, base_delay, factor=factor, sleep=sleep))
        except Exception:
            pass
    assert calls == []


def test_rule20_attempts_of_another_type_raises_type_error():
    """Rule 20: attempts raises TypeError if it is not an int"""
    fn, calls = _failing(0)
    sleep, slept = _recorder()
    for bad in ("3", 3.5, None, [2]):
        with pytest.raises(TypeError):
            asyncio.run(retry_async(fn, bad, 0.5, sleep=sleep))


def test_rule21_bool_attempts_raises_type_error():
    """Rule 21: (bool is not accepted)"""
    fn, calls = _failing(1)
    sleep, slept = _recorder()
    with pytest.raises(TypeError):
        asyncio.run(retry_async(fn, True, 0.25, sleep=sleep))
    with pytest.raises(TypeError):
        asyncio.run(retry_async(fn, True, 0.0, factor=1.5, max_delay=2.0, sleep=sleep))


def test_rule22_attempts_below_one_raises_value_error():
    """Rule 22: and ValueError if attempts < 1"""
    fn, calls = _failing(0)
    sleep, slept = _recorder()
    for bad in (0, -1, -10):
        with pytest.raises(ValueError):
            asyncio.run(retry_async(fn, bad, 0.5, sleep=sleep))


def test_rule23_negative_base_delay_raises_value_error():
    """Rule 23: base_delay < 0 raises ValueError"""
    fn, calls = _failing(0)
    sleep, slept = _recorder()
    for bad in (-0.5, -3):
        with pytest.raises(ValueError):
            asyncio.run(retry_async(fn, 2, bad, sleep=sleep))


def test_rule24_factor_below_one_raises_value_error():
    """Rule 24: factor < 1 raises ValueError"""
    fn, calls = _failing(0)
    sleep, slept = _recorder()
    for bad in (0.5, 0.25, -2.0):
        with pytest.raises(ValueError):
            asyncio.run(retry_async(fn, 2, 1.5, factor=bad, sleep=sleep))
