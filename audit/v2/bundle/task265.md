# task265: Async Resource Pool with Timeout

## Description

In src/solution.py implement class AsyncPool using only the Python standard library. AsyncPool(factory: Callable[[], Awaitable[Any]], max_size: int) manages at most max_size resources; the constructor raises TypeError if max_size is not an int (bool is not accepted) and ValueError if max_size < 1, and it never calls factory. async acquire(timeout: float | None = None) -> Any returns an idle resource when one exists (the most recently released one first); otherwise, when fewer than max_size resources exist, it awaits factory() to create a new one; otherwise it waits until a resource is released. timeout None waits without limit; timeout < 0 raises ValueError; otherwise, when no free slot became available within timeout seconds, acquire raises TimeoutError and leaves the pool unchanged (the timeout bounds only the wait for a slot, not the time factory() takes to create a resource), so a later release still lets exactly one waiting acquire succeed. When factory raises, the exception propagates and the pool is unchanged. release(resource: Any) -> None moves a resource from the in-use set back to the idle set and wakes one waiting acquire; it raises ValueError when resource is not currently in use, including when it is released a second time. lease(timeout: float | None = None) is an async context manager: async with pool.lease() as r acquires r on entry and releases it on exit, also when the body raises. async close() -> None marks the pool closed, awaits resource.close() for every created resource (idle or in use) that has a close attribute, skips resources without one, and empties the pool; after close, acquire raises RuntimeError before waiting; acquire calls that were waiting for a slot when close ran are woken and raise RuntimeError; an acquire whose factory() call was in progress during close awaits close() on that new resource when it has one, discards it, and raises RuntimeError, so no resource outlives close. The read-only int properties are size (resources created and not yet closed), idle, and in_use. Waiting happens only through asyncio primitives; the pool never calls time.sleep. Tests observe that 5 concurrent leases on a pool with max_size 2 never see in_use above 2 and create exactly 2 resources, and that an acquire with timeout 0.01 while both resources are held raises TimeoutError. Example: created = []; async def factory(): r = object(); created.append(r); return r; pool = AsyncPool(factory, 2); a = await pool.acquire(); b = await pool.acquire(); pool.size is 2, pool.idle is 0 and pool.in_use is 2; pool.release(a) makes pool.idle 1 and pool.in_use 1; c = await pool.acquire() is a; await pool.acquire(timeout=0.01) raises TimeoutError; pool.release(object()) raises ValueError; await pool.close(); pool.size is 0; await pool.acquire() raises RuntimeError.

## Reference solution (src/solution.py)

```python
"""Asyncio resource pool with lazy creation, timeouts and leases."""

import asyncio
import contextlib


class AsyncPool:
    def __init__(self, factory, max_size):
        if isinstance(max_size, bool) or not isinstance(max_size, int):
            raise TypeError("max_size must be an int")
        if max_size < 1:
            raise ValueError("max_size must be >= 1")
        self._factory = factory
        self._max_size = max_size
        self._idle = []
        self._in_use = []
        self._closed = False
        self._waiting = 0
        self._permits = asyncio.Semaphore(max_size)

    @property
    def size(self):
        return len(self._idle) + len(self._in_use)

    @property
    def idle(self):
        return len(self._idle)

    @property
    def in_use(self):
        return len(self._in_use)

    async def acquire(self, timeout=None):
        if self._closed:
            raise RuntimeError("pool is closed")
        if timeout is not None and timeout < 0:
            raise ValueError("timeout must be >= 0")
        self._waiting += 1
        try:
            if timeout is None or not self._permits.locked():
                await self._permits.acquire()
            else:
                try:
                    await asyncio.wait_for(self._permits.acquire(), timeout)
                except asyncio.TimeoutError:
                    raise TimeoutError("no resource available within %s seconds" % timeout)
        finally:
            self._waiting -= 1
        if self._closed:
            self._permits.release()
            raise RuntimeError("pool is closed")
        try:
            resource = self._idle.pop() if self._idle else await self._factory()
        except BaseException:
            self._permits.release()
            raise
        if self._closed:
            close = getattr(resource, "close", None)
            if close is not None:
                await close()
            self._permits.release()
            raise RuntimeError("pool is closed")
        self._in_use.append(resource)
        return resource

    def release(self, resource):
        for index, held in enumerate(self._in_use):
            if held is resource:
                del self._in_use[index]
                self._idle.append(resource)
                self._permits.release()
                return
        raise ValueError("resource is not in use")

    @contextlib.asynccontextmanager
    async def lease(self, timeout=None):
        resource = await self.acquire(timeout)
        try:
            yield resource
        finally:
            self.release(resource)

    async def close(self):
        self._closed = True
        for _ in range(self._waiting):
            self._permits.release()
        for resource in self._idle + self._in_use:
            close = getattr(resource, "close", None)
            if close is not None:
                await close()
        self._idle.clear()
        self._in_use.clear()
```

## Full test suite (tests/test_solution.py)

```python
import asyncio

import pytest

from src.solution import AsyncPool


class Resource:
    def __init__(self, number):
        self.number = number
        self.closed = False

    async def close(self):
        self.closed = True


def make_factory(cls=Resource):
    created = []

    async def factory():
        resource = cls(len(created))
        created.append(resource)
        return resource

    return factory, created


async def settle(rounds=10):
    for _ in range(rounds):
        await asyncio.sleep(0)


def test_example_from_description():
    async def main():
        created = []

        async def factory():
            r = object()
            created.append(r)
            return r

        pool = AsyncPool(factory, 2)
        a = await pool.acquire()
        b = await pool.acquire()
        assert pool.size == 2
        assert pool.idle == 0
        assert pool.in_use == 2
        pool.release(a)
        assert pool.idle == 1
        assert pool.in_use == 1
        c = await pool.acquire()
        assert c is a
        with pytest.raises(TimeoutError):
            await pool.acquire(timeout=0.01)
        with pytest.raises(ValueError):
            pool.release(object())
        await pool.close()
        assert pool.size == 0
        with pytest.raises(RuntimeError):
            await pool.acquire()
        assert len(created) == 2
        assert b in created

    asyncio.run(main())


def test_five_concurrent_leases_never_exceed_max_size_two():
    async def main():
        factory, created = make_factory()
        pool = AsyncPool(factory, 2)
        peak = [0]

        async def job(i):
            async with pool.lease() as resource:
                peak[0] = max(peak[0], pool.in_use)
                assert pool.in_use <= 2
                await settle(3)
                return resource

        results = await asyncio.gather(*(job(i) for i in range(5)))
        assert peak[0] == 2
        assert len(created) == 2
        assert all(r in created for r in results)
        assert pool.in_use == 0
        assert pool.idle == 2
        assert pool.size == 2

    asyncio.run(main())


def test_lease_releases_when_the_body_raises():
    async def main():
        factory, created = make_factory()
        pool = AsyncPool(factory, 1)
        with pytest.raises(KeyError):
            async with pool.lease() as resource:
                assert pool.in_use == 1
                raise KeyError("inside")
        assert pool.in_use == 0
        assert pool.idle == 1
        again = await pool.acquire()
        assert again is resource
        assert len(created) == 1

    asyncio.run(main())


def test_max_size_below_one_or_bool_raises_and_factory_is_not_called():
    factory, created = make_factory()
    with pytest.raises(ValueError):
        AsyncPool(factory, 0)
    with pytest.raises(ValueError):
        AsyncPool(factory, -1)
    with pytest.raises(TypeError):
        AsyncPool(factory, True)
    with pytest.raises(TypeError):
        AsyncPool(factory, 1.0)
    pool = AsyncPool(factory, 1)
    assert created == []
    assert pool.size == 0
    assert pool.idle == 0
    assert pool.in_use == 0


def test_timeout_does_not_leak_a_permit():
    async def main():
        factory, created = make_factory()
        pool = AsyncPool(factory, 1)
        held = await pool.acquire()
        with pytest.raises(TimeoutError):
            await pool.acquire(timeout=0.01)
        with pytest.raises(TimeoutError):
            async with pool.lease(timeout=0.01):
                pass
        assert pool.in_use == 1
        assert pool.idle == 0
        waiter = asyncio.create_task(pool.acquire())
        await settle()
        assert not waiter.done()
        pool.release(held)
        await settle()
        assert waiter.done()
        assert waiter.result() is held
        assert pool.in_use == 1
        assert len(created) == 1

    asyncio.run(main())


def test_releasing_unknown_or_already_released_resource_raises():
    async def main():
        factory, created = make_factory()
        pool = AsyncPool(factory, 2)
        with pytest.raises(ValueError):
            pool.release(Resource(99))
        a = await pool.acquire()
        pool.release(a)
        with pytest.raises(ValueError):
            pool.release(a)
        assert pool.idle == 1
        assert pool.in_use == 0
        assert pool.size == 1

    asyncio.run(main())


def test_resources_are_created_lazily_and_reused_most_recent_first():
    async def main():
        factory, created = make_factory()
        pool = AsyncPool(factory, 3)
        assert created == []
        a = await pool.acquire()
        assert len(created) == 1
        pool.release(a)
        assert await pool.acquire() is a
        assert len(created) == 1
        b = await pool.acquire()
        assert len(created) == 2
        pool.release(a)
        pool.release(b)
        assert pool.idle == 2
        assert await pool.acquire() is b
        assert await pool.acquire() is a
        assert pool.size == 2
        assert pool.in_use == 2

    asyncio.run(main())


def test_factory_failure_propagates_and_does_not_consume_a_permit():
    async def main():
        calls = []

        async def factory():
            calls.append(1)
            if len(calls) == 1:
                raise OSError("cannot connect")
            return Resource(len(calls))

        pool = AsyncPool(factory, 2)
        with pytest.raises(OSError):
            await pool.acquire()
        assert pool.size == 0
        assert pool.in_use == 0
        a = await pool.acquire()
        b = await pool.acquire()
        assert a is not b
        assert pool.size == 2
        with pytest.raises(TimeoutError):
            await pool.acquire(timeout=0.01)

    asyncio.run(main())


def test_close_closes_resources_with_close_and_skips_others():
    async def main():
        class Plain:
            pass

        factory, created = make_factory()
        pool = AsyncPool(factory, 3)
        a = await pool.acquire()
        b = await pool.acquire()
        pool.release(b)
        await pool.close()
        assert a.closed is True
        assert b.closed is True
        assert pool.size == 0
        assert pool.idle == 0
        assert pool.in_use == 0
        with pytest.raises(RuntimeError):
            await pool.acquire()
        with pytest.raises(RuntimeError):
            async with pool.lease():
                pass
        plain_factory, plain_created = make_factory(lambda n: Plain())
        other = AsyncPool(plain_factory, 1)
        await other.acquire()
        await other.close()
        assert len(plain_created) == 1
        assert other.size == 0

    asyncio.run(main())


def test_negative_timeout_raises_and_zero_timeout_is_a_boundary():
    async def main():
        factory, created = make_factory()
        pool = AsyncPool(factory, 1)
        with pytest.raises(ValueError):
            await pool.acquire(timeout=-0.001)
        assert created == []
        a = await pool.acquire(timeout=0)
        assert a is created[0]
        with pytest.raises(TimeoutError):
            await pool.acquire(timeout=0)
        pool.release(a)
        assert await pool.acquire(timeout=0) is a
        assert pool.in_use == 1

    asyncio.run(main())


def test_waiting_acquire_receives_the_released_resource():
    async def main():
        factory, created = make_factory()
        pool = AsyncPool(factory, 2)
        a = await pool.acquire()
        b = await pool.acquire()
        first = asyncio.create_task(pool.acquire())
        second = asyncio.create_task(pool.acquire())
        await settle()
        assert not first.done()
        assert not second.done()
        assert pool.in_use == 2
        pool.release(b)
        await settle()
        assert first.done()
        assert first.result() is b
        assert not second.done()
        pool.release(a)
        await settle()
        assert second.result() is a
        assert pool.in_use == 2
        assert pool.idle == 0
        assert len(created) == 2

    asyncio.run(main())


def test_close_wakes_waiters_and_discards_a_resource_created_during_close():
    async def scenario():
        started = asyncio.Event()
        finish = asyncio.Event()
        closed = []

        class Res:
            async def close(self):
                closed.append(self)

        async def slow_factory():
            started.set()
            await finish.wait()
            return Res()

        pool = AsyncPool(slow_factory, 1)
        creating = asyncio.create_task(pool.acquire())
        await started.wait()
        waiting = asyncio.create_task(pool.acquire())
        await asyncio.sleep(0)
        await pool.close()
        with pytest.raises(RuntimeError):
            await waiting
        finish.set()
        with pytest.raises(RuntimeError):
            await creating
        assert len(closed) == 1
        assert pool.size == 0 and pool.idle == 0 and pool.in_use == 0
    asyncio.run(scenario())
```
