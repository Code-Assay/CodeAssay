import asyncio

import pytest

from src.solution import AsyncCache


async def spin(times=50):
    # Lets the other tasks run; no real time passes.
    for _ in range(times):
        await asyncio.sleep(0)


async def echo(key):
    return key


def test_rule01_loader_that_is_not_callable():
    """Rule 1: loader must be callable [...] otherwise TypeError for the loader"""
    for bad in (None, 42, ["x"], {"k": 1}):
        with pytest.raises(TypeError):
            AsyncCache(bad, 5, lambda: 0.0)


def test_rule02_ttl_zero_or_negative():
    """Rule 2: ttl a [...] positive [...] otherwise [...] ValueError for ttl"""
    for bad in (0.0, -2.5, -7):
        with pytest.raises(ValueError):
            AsyncCache(echo, bad, lambda: 0.0)


def test_rule03_ttl_that_is_not_a_number():
    """Rule 3: ttl a [...] int or float [...] otherwise [...] ValueError for ttl"""
    for bad in (None, "2.5", [3]):
        with pytest.raises(ValueError):
            AsyncCache(echo, bad, lambda: 0.0)


def test_rule04_ttl_true():
    """Rule 4: (bool [...] excluded) [...] ValueError for ttl"""
    with pytest.raises(ValueError):
        AsyncCache(echo, True, lambda: 0.0)


def test_rule05_ttl_nan():
    """Rule 5: NaN [...] excluded) [...] ValueError for ttl"""
    with pytest.raises(ValueError):
        AsyncCache(echo, float("nan"), lambda: 0.0)


def test_rule06_ttl_infinity():
    """Rule 6: and infinity excluded) [...] ValueError for ttl"""
    with pytest.raises(ValueError):
        AsyncCache(echo, float("inf"), lambda: 0.0)


def test_rule10_entry_time_is_read_after_the_load():
    """Rule 10: with the time read from clock after the load completes"""
    async def scenario():
        now = [100.0]
        calls = []

        async def loader(key):
            calls.append(key)
            await asyncio.sleep(0)
            now[0] = 106.0
            return key * 2

        cache = AsyncCache(loader, 10, lambda: now[0])
        assert await cache.get("ab") == "abab"
        now[0] = 115.5
        assert await cache.get("ab") == "abab"
        assert calls == ["ab"]
    asyncio.run(scenario())


def test_rule12_loader_that_does_not_suspend_gives_hits():
    """Rule 12: a loader that returns without awaiting finishes before any other caller runs, so those callers are hits"""
    async def scenario():
        calls = []

        async def loader(key):
            calls.append(key)
            return len(calls)

        cache = AsyncCache(loader, 30, lambda: 7.0)
        await asyncio.gather(
            cache.get("x"), cache.get("y"), cache.get("x"), cache.get("y"), cache.get("x")
        )
        assert calls == ["x", "y"]
        stats = cache.stats
        assert stats["hits"] == 3
        assert stats["misses"] == 2
    asyncio.run(scenario())


def test_rule13_cancelled_follower_leaves_the_load_alone():
    """Rule 13: cancelling a follower does not affect the load"""
    async def scenario():
        release = asyncio.Event()
        calls = []

        async def loader(key):
            calls.append(key)
            await release.wait()
            return key.upper()

        cache = AsyncCache(loader, 60, lambda: 0.0)
        leader = asyncio.create_task(cache.get("job"))
        await spin()
        doomed = asyncio.create_task(cache.get("job"))
        other = asyncio.create_task(cache.get("job"))
        await spin()
        doomed.cancel()
        await spin()
        release.set()
        await spin()
        assert leader.done() and other.done()
        assert leader.result() == "JOB"
        assert other.result() == "JOB"
        assert calls == ["job"]
    asyncio.run(scenario())


def test_rule14_cancelled_leader_cancels_the_load():
    """Rule 14: cancelling the leader cancels the load"""
    async def scenario():
        release = asyncio.Event()
        events = []

        async def loader(key):
            events.append("started")
            await release.wait()
            events.append("finished")
            return "value"

        cache = AsyncCache(loader, 60, lambda: 0.0)
        leader = asyncio.create_task(cache.get("job"))
        await spin()
        leader.cancel()
        await spin()
        release.set()
        await spin()
        assert "finished" not in events
    asyncio.run(scenario())


def test_rule15_followers_of_a_cancelled_leader_are_cancelled():
    """Rule 15: and the followers receive that cancellation"""
    async def scenario():
        release = asyncio.Event()

        async def loader(key):
            await release.wait()
            return "value"

        cache = AsyncCache(loader, 60, lambda: 0.0)
        leader = asyncio.create_task(cache.get("job"))
        await spin()
        followers = [asyncio.create_task(cache.get("job")) for _ in range(3)]
        await spin()
        leader.cancel()
        await spin()
        received = [task.done() and task.cancelled() for task in followers]
        for task in followers:
            task.cancel()
        await asyncio.gather(*followers, return_exceptions=True)
        assert received == [True, True, True]
    asyncio.run(scenario())


def test_rule18_invalidate_drops_the_entry():
    """Rule 18: drops a stored entry"""
    async def scenario():
        calls = []

        async def loader(key):
            calls.append(key)
            return key

        cache = AsyncCache(loader, 50, lambda: 3.0)
        await cache.get("p")
        await cache.get("q")
        cache.invalidate("p")
        await cache.get("q")
        await cache.get("p")
        assert calls == ["p", "q", "p"]
    asyncio.run(scenario())


def test_rule21_clear_drops_every_entry():
    """Rule 21: drops every stored entry"""
    async def scenario():
        calls = []

        async def loader(key):
            calls.append(key)
            return key

        cache = AsyncCache(loader, 50, lambda: 3.0)
        for key in ("a", "b", "c"):
            await cache.get(key)
        cache.clear()
        for key in ("c", "a", "b"):
            await cache.get(key)
        assert calls == ["a", "b", "c", "c", "a", "b"]
    asyncio.run(scenario())


def test_rule22_clear_returns_none():
    """Rule 22: clear() -> None"""
    async def scenario():
        cache = AsyncCache(echo, 5, lambda: 0.0)
        assert cache.clear() is None
        await cache.get("k")
        assert cache.clear() is None
    asyncio.run(scenario())
