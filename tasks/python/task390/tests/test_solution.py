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


def test_example_from_description():
    fake = Fake()
    limiter = make(2, 1.0, fake)
    asyncio.run(acquire_n(limiter, 4))
    assert fake.sleeps == [0.5, 0.5]
    assert fake.now == 1.0


def test_try_acquire_burst_then_false_without_sleeping():
    fake = Fake()
    limiter = make(3, 1.0, fake)
    assert [limiter.try_acquire() for _ in range(4)] == [True, True, True, False]
    assert fake.sleeps == []


def test_invalid_rate_or_per_raises_value_error():
    fake = Fake()
    for bad in (0, 0.5, -1, True, "2", None):
        with pytest.raises(ValueError):
            make(bad, 1.0, fake)
    for bad in (0, -1, True, "1", None):
        with pytest.raises(ValueError):
            make(2, bad, fake)
    assert make(1, 0.5, fake).try_acquire() is True


def test_non_callable_clock_or_sleep_raises_type_error():
    fake = Fake()
    with pytest.raises(TypeError):
        AsyncRateLimiter(2, 1.0, 0.0, fake.sleep)
    with pytest.raises(TypeError):
        AsyncRateLimiter(2, 1.0, fake.clock, None)


def test_tokens_refill_continuously():
    fake = Fake()
    limiter = make(2, 1.0, fake)
    assert limiter.try_acquire() and limiter.try_acquire()
    fake.now = 0.25
    assert limiter.try_acquire() is False
    fake.now = 0.5
    assert limiter.try_acquire() is True
    assert limiter.try_acquire() is False


def test_burst_is_capped_at_rate_tokens():
    fake = Fake()
    limiter = make(3, 1.0, fake)
    for _ in range(3):
        assert limiter.try_acquire() is True
    fake.now = 100.0
    assert [limiter.try_acquire() for _ in range(4)] == [True, True, True, False]


def test_acquire_sleeps_only_for_the_missing_fraction():
    fake = Fake()
    limiter = make(4, 2.0, fake)
    for _ in range(4):
        assert limiter.try_acquire() is True
    fake.now = 0.25
    asyncio.run(limiter.acquire())
    assert fake.sleeps == [0.25]
    assert fake.now == 0.5
    assert limiter.try_acquire() is False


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


def test_fractional_rate_above_one_caps_the_burst():
    fake = Fake()
    limiter = make(1.5, 1.0, fake)
    assert limiter.try_acquire() is True
    assert limiter.try_acquire() is False
    asyncio.run(limiter.acquire())
    assert fake.sleeps == [1 / 3]
    assert fake.now == 1 / 3
    assert limiter.try_acquire() is False


def test_concurrent_acquires_wait_in_turn():
    fake = Fake()
    limiter = make(1, 1.0, fake)

    async def main():
        await asyncio.gather(limiter.acquire(), limiter.acquire(), limiter.acquire())

    asyncio.run(main())
    assert fake.sleeps == [1.0, 1.0]
    assert fake.now == 2.0


def test_mixing_try_acquire_and_acquire():
    fake = Fake()
    limiter = make(2, 1.0, fake)
    asyncio.run(limiter.acquire())
    assert limiter.try_acquire() is True
    assert limiter.try_acquire() is False
    asyncio.run(limiter.acquire())
    assert fake.sleeps == [0.5]
    assert fake.now == 0.5


def test_per_longer_than_one_second():
    fake = Fake()
    limiter = make(10, 5.0, fake)
    assert all(limiter.try_acquire() for _ in range(10))
    asyncio.run(limiter.acquire())
    assert fake.sleeps == [0.5]
    fake.now = 1.0
    assert [limiter.try_acquire() for _ in range(2)] == [True, False]


def test_partial_bucket_does_not_overflow_after_long_idle():
    fake = Fake()
    limiter = make(2, 1.0, fake)
    assert limiter.try_acquire() is True
    fake.now = 10.0
    assert [limiter.try_acquire() for _ in range(3)] == [True, True, False]


def test_clock_start_offset_is_respected():
    fake = Fake(now=50.0)
    limiter = make(2, 1.0, fake)
    assert limiter.try_acquire() and limiter.try_acquire()
    fake.now = 50.5
    assert limiter.try_acquire() is True
    asyncio.run(limiter.acquire())
    assert fake.sleeps == [0.5]
    assert fake.now == 51.0


def test_backward_clock_adds_no_tokens_and_nan_parameters_are_rejected():
    clock = [10.0]

    async def sleep(seconds):
        clock[0] += seconds

    limiter = AsyncRateLimiter(2, 1.0, lambda: clock[0], sleep)
    assert limiter.try_acquire() and limiter.try_acquire()
    clock[0] = 5.0
    assert limiter.try_acquire() is False
    clock[0] = 5.5
    assert limiter.try_acquire() is True
    for bad in (float("nan"), float("inf")):
        with pytest.raises(ValueError):
            AsyncRateLimiter(bad, 1.0, lambda: 0.0, sleep)
        with pytest.raises(ValueError):
            AsyncRateLimiter(2, bad, lambda: 0.0, sleep)
