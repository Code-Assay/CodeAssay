import asyncio

import pytest

from src.solution import AsyncPool


GUARD = 5


class Closable:
    def __init__(self):
        self.closed = 0

    async def close(self):
        self.closed += 1


async def close_while_factory_is_in_progress(new_resource):
    """One acquire is inside factory() when close() starts. Returns the pool and the task of that acquire."""
    started = asyncio.Event()
    finish = asyncio.Event()

    async def factory():
        started.set()
        await finish.wait()
        return new_resource

    pool = AsyncPool(factory, 2)
    creating = asyncio.create_task(pool.acquire())
    await asyncio.wait_for(started.wait(), GUARD)
    closing = asyncio.create_task(pool.close())
    for _ in range(5):
        await asyncio.sleep(0)
    finish.set()
    await asyncio.wait_for(closing, GUARD)
    return pool, creating


def test_rule01_max_size_that_is_not_an_int_raises_type_error():
    """Rule 1: the constructor raises TypeError if max_size is not an int"""
    async def factory():
        return object()

    async def main():
        for bad in (2.0, 3.5, "3", None):
            with pytest.raises(TypeError):
                AsyncPool(factory, bad)

    asyncio.run(main())


def test_rule02_bool_max_size_raises_type_error():
    """Rule 2: (bool is not accepted)"""
    async def factory():
        return object()

    async def main():
        with pytest.raises(TypeError):
            AsyncPool(factory, True)

    asyncio.run(main())


def test_rule03_max_size_below_one_raises_value_error():
    """Rule 3: and ValueError if max_size < 1"""
    async def factory():
        return object()

    async def main():
        for bad in (0, -5):
            with pytest.raises(ValueError):
                AsyncPool(factory, bad)

    asyncio.run(main())


def test_rule04_constructor_does_not_call_factory():
    """Rule 4: and it never calls factory"""
    calls = []

    async def make():
        return object()

    def factory():
        calls.append(1)
        return make()

    async def main():
        AsyncPool(factory, 2)
        assert calls == []
        AsyncPool(factory, 4)
        assert calls == []

    asyncio.run(main())


def test_rule10_negative_timeout_raises_value_error():
    """Rule 10: timeout < 0 raises ValueError"""
    async def main():
        async def factory():
            return object()

        pool = AsyncPool(factory, 1)
        with pytest.raises(ValueError):
            await pool.acquire(timeout=-1)
        await pool.acquire()
        with pytest.raises(ValueError):
            await pool.acquire(timeout=-2.5)

    asyncio.run(main())


def test_rule13_timeout_does_not_bound_the_time_of_factory():
    """Rule 13: (the timeout bounds only the wait for a slot, not the time factory() takes to create a resource)"""
    async def main():
        made = []

        async def factory():
            await asyncio.sleep(0.2)
            made.append(object())
            return made[-1]

        pool = AsyncPool(factory, 1)
        resource = await pool.acquire(timeout=0.02)
        assert len(made) == 1
        assert resource is made[0]

    asyncio.run(main())


def test_rule14_exception_of_factory_propagates():
    """Rule 14: When factory raises, the exception propagates"""
    class Boom(Exception):
        pass

    async def main():
        async def broken():
            raise Boom("no resource")

        async def dividing():
            return 1 // 0

        pool = AsyncPool(broken, 3)
        with pytest.raises(Boom):
            await pool.acquire()
        with pytest.raises(Boom):
            await pool.acquire(timeout=1)
        other = AsyncPool(dividing, 3)
        with pytest.raises(ZeroDivisionError):
            await other.acquire()

    asyncio.run(main())


def test_rule15_pool_is_unchanged_after_factory_raises():
    """Rule 15: and the pool is unchanged"""
    async def main():
        made = []
        calls = []

        async def factory():
            calls.append(1)
            if len(calls) in (2, 3):
                raise LookupError("down")
            made.append(object())
            return made[-1]

        pool = AsyncPool(factory, 2)
        first = await pool.acquire()
        for _ in range(2):
            with pytest.raises(LookupError):
                await asyncio.wait_for(pool.acquire(), GUARD)
            assert (pool.size, pool.idle, pool.in_use) == (1, 0, 1)
        second = await asyncio.wait_for(pool.acquire(), GUARD)
        assert first is made[0]
        assert second is made[1]
        assert (pool.size, pool.idle, pool.in_use) == (2, 0, 2)

    asyncio.run(main())


def test_rule16_release_returns_none():
    """Rule 16: release(resource: Any) -> None"""
    async def main():
        async def factory():
            return object()

        pool = AsyncPool(factory, 2)
        a = await pool.acquire()
        b = await pool.acquire()
        assert pool.release(b) is None
        assert pool.release(a) is None

    asyncio.run(main())


def test_rule20_second_release_raises_value_error():
    """Rule 20: including when it is released a second time"""
    async def main():
        async def factory():
            return object()

        pool = AsyncPool(factory, 2)
        a = await pool.acquire()
        b = await pool.acquire()
        pool.release(b)
        with pytest.raises(ValueError):
            pool.release(b)
        pool.release(a)
        with pytest.raises(ValueError):
            pool.release(a)

    asyncio.run(main())


def test_rule22_lease_releases_on_normal_exit():
    """Rule 22: and releases it on exit"""
    async def main():
        async def factory():
            return object()

        pool = AsyncPool(factory, 1)
        async with pool.lease():
            pass
        assert pool.in_use == 0
        assert pool.idle == 1
        await asyncio.wait_for(pool.acquire(), GUARD)
        assert pool.in_use == 1
        assert pool.idle == 0

    asyncio.run(main())


def test_rule24_close_returns_none():
    """Rule 24: async close() -> None"""
    async def main():
        async def factory():
            return Closable()

        pool = AsyncPool(factory, 2)
        a = await pool.acquire()
        await pool.acquire()
        pool.release(a)
        assert await pool.close() is None
        assert await AsyncPool(factory, 1).close() is None

    asyncio.run(main())


def test_rule32_resource_created_during_close_is_closed():
    """Rule 32: an acquire whose factory() call was in progress during close awaits close() on that new resource"""
    async def main():
        late = Closable()
        pool, creating = await close_while_factory_is_in_progress(late)
        with pytest.raises(RuntimeError):
            await asyncio.wait_for(creating, GUARD)
        assert late.closed >= 1

    asyncio.run(main())


def test_rule33_resource_without_close_created_during_close():
    """Rule 33: when it has one"""
    async def main():
        pool, creating = await close_while_factory_is_in_progress(object())
        with pytest.raises(RuntimeError):
            await asyncio.wait_for(creating, GUARD)

    asyncio.run(main())


def test_rule34_resource_created_during_close_is_not_kept():
    """Rule 34: discards it"""
    async def main():
        pool, creating = await close_while_factory_is_in_progress(Closable())
        with pytest.raises(RuntimeError):
            await asyncio.wait_for(creating, GUARD)
        assert pool.size == 0
        assert pool.idle == 0
        assert pool.in_use == 0

    asyncio.run(main())


def test_rule35_acquire_with_factory_in_progress_during_close_raises():
    """Rule 35: and raises RuntimeError"""
    async def main():
        pool, creating = await close_while_factory_is_in_progress(Closable())
        with pytest.raises(RuntimeError):
            await asyncio.wait_for(creating, GUARD)

    asyncio.run(main())


def test_rule36_properties_are_read_only():
    """Rule 36: The read-only [...] properties are size [...], idle, and in_use"""
    async def main():
        async def factory():
            return object()

        pool = AsyncPool(factory, 4)
        await pool.acquire()
        await pool.acquire()
        c = await pool.acquire()
        pool.release(c)
        for name in ("size", "idle", "in_use"):
            try:
                setattr(pool, name, 9)
            except Exception:
                pass
        assert pool.size == 3
        assert pool.idle == 1
        assert pool.in_use == 2

    asyncio.run(main())


def test_rule37_properties_are_ints():
    """Rule 37: int properties"""
    async def main():
        async def factory():
            return object()

        pool = AsyncPool(factory, 3)
        for name in ("size", "idle", "in_use"):
            assert isinstance(getattr(pool, name), int)
        a = await pool.acquire()
        await pool.acquire()
        pool.release(a)
        for name in ("size", "idle", "in_use"):
            assert isinstance(getattr(pool, name), int)

    asyncio.run(main())
