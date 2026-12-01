import asyncio

import pytest

from src.solution import AsyncCache


class Clock:
    def __init__(self, value=0.0):
        self.value = value

    def __call__(self):
        return self.value


def make_loader(calls, delay=0.0, fail_on=()):
    async def loader(key):
        calls.append(key)
        if delay:
            await asyncio.sleep(delay)
        if key in fail_on:
            raise KeyError(key)
        return f"value-{key}-{len(calls)}"
    return loader


def test_worked_example():
    async def scenario():
        calls = []
        clock = Clock()
        cache = AsyncCache(make_loader(calls, delay=0.01), 10, clock)
        results = await asyncio.gather(*(cache.get("a") for _ in range(20)))
        assert results == ["value-a-1"] * 20
        assert cache.stats == {"hits": 0, "misses": 20, "loads": 1}
        assert await cache.get("a") == "value-a-1"
        assert cache.stats["hits"] == 1
        clock.value = 10
        assert await cache.get("a") == "value-a-2"
        assert cache.stats == {"hits": 1, "misses": 21, "loads": 2}
    asyncio.run(scenario())


def test_constructor_validation():
    async def loader(key):
        return key
    with pytest.raises(TypeError):
        AsyncCache("nope", 1, Clock())
    for ttl in (0, -1, True, "1"):
        with pytest.raises(ValueError):
            AsyncCache(loader, ttl, Clock())


def test_fresh_entry_is_a_hit_until_ttl_boundary():
    async def scenario():
        calls = []
        clock = Clock()
        cache = AsyncCache(make_loader(calls), 5, clock)
        await cache.get("k")
        clock.value = 4.999
        assert await cache.get("k") == "value-k-1"
        clock.value = 5
        assert await cache.get("k") == "value-k-2"
        assert calls == ["k", "k"]
    asyncio.run(scenario())


def test_different_keys_load_separately():
    async def scenario():
        calls = []
        cache = AsyncCache(make_loader(calls, delay=0.005), 10, Clock())
        results = await asyncio.gather(cache.get("a"), cache.get("b"), cache.get("a"))
        assert results[0] == results[2]
        assert sorted(calls) == ["a", "b"]
        assert cache.stats == {"hits": 0, "misses": 3, "loads": 2}
        assert cache.size == 2
    asyncio.run(scenario())


def test_loader_failure_reaches_every_waiter_and_stores_nothing():
    async def scenario():
        calls = []
        cache = AsyncCache(make_loader(calls, delay=0.005, fail_on={"bad"}), 10, Clock())
        results = await asyncio.gather(*(cache.get("bad") for _ in range(3)), return_exceptions=True)
        assert all(isinstance(r, KeyError) for r in results)
        assert calls == ["bad"]
        assert cache.size == 0
        with pytest.raises(KeyError):
            await cache.get("bad")
        assert calls == ["bad", "bad"]
        assert cache.stats == {"hits": 0, "misses": 4, "loads": 2}
    asyncio.run(scenario())


def test_invalidate_and_clear():
    async def scenario():
        calls = []
        cache = AsyncCache(make_loader(calls), 10, Clock())
        await cache.get("a")
        await cache.get("b")
        assert cache.invalidate("a") is True
        assert cache.invalidate("a") is False
        assert cache.invalidate("zzz") is False
        assert cache.size == 1
        assert await cache.get("a") == "value-a-3"
        cache.clear()
        assert cache.size == 0
        assert await cache.get("b") == "value-b-4"
    asyncio.run(scenario())


def test_invalidate_does_not_cancel_an_inflight_load():
    async def scenario():
        calls = []
        cache = AsyncCache(make_loader(calls, delay=0.01), 10, Clock())
        task = asyncio.create_task(cache.get("a"))
        await asyncio.sleep(0)
        assert cache.invalidate("a") is False
        assert await task == "value-a-1"
        assert cache.size == 1
    asyncio.run(scenario())


def test_stored_time_is_read_after_the_load_completes():
    async def scenario():
        calls = []
        clock = Clock()

        async def slow(key):
            calls.append(key)
            clock.value += 3
            return key

        cache = AsyncCache(slow, 5, clock)
        await cache.get("a")
        clock.value += 4
        assert await cache.get("a") == "a"
        assert calls == ["a"]
        clock.value += 1
        await cache.get("a")
        assert calls == ["a", "a"]
    asyncio.run(scenario())


def test_stats_start_at_zero_and_count_hits():
    async def scenario():
        cache = AsyncCache(make_loader([]), 10, Clock())
        assert cache.stats == {"hits": 0, "misses": 0, "loads": 0}
        assert cache.size == 0
        for _ in range(3):
            await cache.get("x")
        assert cache.stats == {"hits": 2, "misses": 1, "loads": 1}
    asyncio.run(scenario())


def test_second_wave_after_load_shares_the_cached_value():
    async def scenario():
        calls = []
        cache = AsyncCache(make_loader(calls, delay=0.005), 10, Clock())
        first = await asyncio.gather(*(cache.get("a") for _ in range(5)))
        second = await asyncio.gather(*(cache.get("a") for _ in range(5)))
        assert first == second == ["value-a-1"] * 5
        assert cache.stats == {"hits": 5, "misses": 5, "loads": 1}
    asyncio.run(scenario())


def test_cached_value_can_be_none():
    async def scenario():
        async def loader(key):
            return None
        cache = AsyncCache(loader, 10, Clock())
        assert await cache.get("n") is None
        assert await cache.get("n") is None
        assert cache.stats == {"hits": 1, "misses": 1, "loads": 1}
    asyncio.run(scenario())


def test_waiter_cancellation_does_not_break_the_shared_load():
    async def scenario():
        calls = []
        cache = AsyncCache(make_loader(calls, delay=0.01), 10, Clock())
        leader = asyncio.create_task(cache.get("a"))
        await asyncio.sleep(0)
        follower = asyncio.create_task(cache.get("a"))
        await asyncio.sleep(0)
        follower.cancel()
        with pytest.raises(asyncio.CancelledError):
            await follower
        assert await leader == "value-a-1"
        assert calls == ["a"]
    asyncio.run(scenario())


def test_small_ttl_values_are_accepted():
    async def scenario():
        calls = []
        clock = Clock()
        cache = AsyncCache(make_loader(calls), 1, clock)
        await cache.get("a")
        clock.value = 0.5
        await cache.get("a")
        clock.value = 1
        await cache.get("a")
        assert calls == ["a", "a"]
        AsyncCache(make_loader(calls), 0.5, clock)
    asyncio.run(scenario())


def test_nan_ttl_is_rejected_and_a_non_suspending_loader_gives_hits():
    async def scenario():
        with pytest.raises(ValueError):
            AsyncCache(make_loader([]), float("nan"), Clock())
        calls = []
        cache = AsyncCache(make_loader(calls), 10, Clock())
        await asyncio.gather(*(cache.get("a") for _ in range(5)))
        assert calls == ["a"]
        assert cache.stats == {"hits": 4, "misses": 1, "loads": 1}
    asyncio.run(scenario())
