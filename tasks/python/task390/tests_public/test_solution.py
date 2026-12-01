import asyncio

import pytest

from src.solution import AsyncRateLimiter


class Fake:
    def __init__(self, now=0.0, advance=True):
        self.now = now
        self.sleeps = []
        self.advance = advance

    def clock(self):
        return self.now

    async def sleep(self, duration):
        self.sleeps.append(duration)
        if self.advance:
            self.now += duration


def make(rate, per, fake):
    return AsyncRateLimiter(rate, per, fake.clock, fake.sleep)


async def acquire_n(limiter, n):
    for _ in range(n):
        await limiter.acquire()


def test_try_acquire_burst_then_false_without_sleeping():
    fake = Fake()
    limiter = make(3, 1.0, fake)
    assert [limiter.try_acquire() for _ in range(4)] == [True, True, True, False]
    assert fake.sleeps == []


def test_non_callable_clock_or_sleep_raises_type_error():
    fake = Fake()
    with pytest.raises(TypeError):
        AsyncRateLimiter(2, 1.0, 0.0, fake.sleep)
    with pytest.raises(TypeError):
        AsyncRateLimiter(2, 1.0, fake.clock, None)


def test_burst_is_capped_at_rate_tokens():
    fake = Fake()
    limiter = make(3, 1.0, fake)
    for _ in range(3):
        assert limiter.try_acquire() is True
    fake.now = 100.0
    assert [limiter.try_acquire() for _ in range(4)] == [True, True, True, False]


def test_acquire_sleeps_again_when_clock_did_not_advance():
    fake = Fake(advance=False)
    limiter = make(1, 1.0, fake)
    assert limiter.try_acquire() is True

    async def stalled_sleep(duration):
        fake.sleeps.append(duration)
        if len(fake.sleeps) >= 2:
            fake.now += duration

    limiter = AsyncRateLimiter(1, 1.0, fake.clock, stalled_sleep)
    assert limiter.try_acquire() is True
    asyncio.run(limiter.acquire())
    assert fake.sleeps == [1.0, 1.0]
    assert fake.now == 1.0


def test_concurrent_acquires_wait_in_turn():
    fake = Fake()
    limiter = make(1, 1.0, fake)

    async def main():
        await asyncio.gather(limiter.acquire(), limiter.acquire(), limiter.acquire())

    asyncio.run(main())
    assert fake.sleeps == [1.0, 1.0]
    assert fake.now == 2.0


def test_per_longer_than_one_second():
    fake = Fake()
    limiter = make(10, 5.0, fake)
    assert all(limiter.try_acquire() for _ in range(10))
    asyncio.run(limiter.acquire())
    assert fake.sleeps == [0.5]
    fake.now = 1.0
    assert [limiter.try_acquire() for _ in range(2)] == [True, False]


def test_clock_start_offset_is_respected():
    fake = Fake(now=50.0)
    limiter = make(2, 1.0, fake)
    assert limiter.try_acquire() and limiter.try_acquire()
    fake.now = 50.5
    assert limiter.try_acquire() is True
    asyncio.run(limiter.acquire())
    assert fake.sleeps == [0.5]
    assert fake.now == 51.0
