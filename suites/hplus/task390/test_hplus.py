import asyncio

import pytest

from src.solution import AsyncRateLimiter


def test_rule10_clock_that_is_not_callable_raises_type_error():
    """Rule 10: raises TypeError when clock [...] is not callable"""

    async def sleep(duration):
        return None

    for bad in (None, 12.5, "clock"):
        with pytest.raises(TypeError):
            AsyncRateLimiter(3, 2.0, bad, sleep)


def test_rule11_sleep_that_is_not_callable_raises_type_error():
    """Rule 11: raises TypeError when [...] sleep is not callable"""
    for bad in (0.5, "sleep", [1]):
        with pytest.raises(TypeError):
            AsyncRateLimiter(3, 2.0, lambda: 0.0, bad)


def test_rule22_acquire_returns_none():
    """Rule 22: async acquire() -> None"""
    now = [0.0]

    async def sleep(duration):
        now[0] += duration

    limiter = AsyncRateLimiter(1, 2.0, lambda: now[0], sleep)
    assert asyncio.run(limiter.acquire()) is None
    assert asyncio.run(limiter.acquire()) is None


def test_rule25_acquire_sleeps_again_until_the_clock_has_advanced_far_enough():
    """Rule 25: then repeats the refill and check, sleeping again if the clock did not advance far enough, until a token is consumed"""

    def count_sleeps(share_of_short_sleep, short_sleeps):
        now = [7.0]
        sleeps = []

        async def sleep(duration):
            sleeps.append(duration)
            if len(sleeps) <= short_sleeps:
                now[0] += duration * share_of_short_sleep
            else:
                now[0] += duration

        limiter = AsyncRateLimiter(2, 4.0, lambda: now[0], sleep)
        assert limiter.try_acquire() is True
        assert limiter.try_acquire() is True
        asyncio.run(limiter.acquire())
        return len(sleeps)

    assert count_sleeps(0.0, 1) == 2
    assert count_sleeps(0.0, 3) == 4
    assert count_sleeps(0.5, 1) == 2
