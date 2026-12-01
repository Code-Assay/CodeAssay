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


def test_close_wakes_every_waiter():
    async def scenario():
        async def factory():
            return object()

        pool = AsyncPool(factory, 1)
        held = await pool.acquire()
        waiters = [asyncio.create_task(pool.acquire()) for _ in range(3)]
        await asyncio.sleep(0)
        await pool.close()
        for w in waiters:
            with pytest.raises(RuntimeError):
                await asyncio.wait_for(w, 1)
        assert pool.size == 0
    asyncio.run(scenario())
