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
