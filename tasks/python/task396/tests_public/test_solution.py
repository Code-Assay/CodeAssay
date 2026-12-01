import asyncio

import pytest

from src.solution import BatchWriter


class Clock:
    def __init__(self, value=0.0):
        self.value = value

    def __call__(self):
        return self.value


def recorder(delay=0.0):
    batches = []

    async def flush(items):
        if delay:
            await asyncio.sleep(delay)
        batches.append(items)
    return flush, batches


def run(coro):
    return asyncio.run(coro)


def test_validation():
    flush, _ = recorder()
    with pytest.raises(TypeError):
        BatchWriter("flush", 1, 1, Clock())
    for size in (0, -1, True, 2.0):
        with pytest.raises(ValueError):
            BatchWriter(flush, size, 1, Clock())
    for interval in (0, -1, True, "1", float("nan"), float("inf")):
        with pytest.raises(ValueError):
            BatchWriter(flush, 1, interval, Clock())


def test_flush_if_due_and_flush_now_return_values():
    async def scenario():
        flush, batches = recorder()
        clock = Clock()
        w = BatchWriter(flush, 10, 5, clock)
        assert await w.flush_if_due() is False
        assert await w.flush_now() is False
        await w.add("x")
        assert await w.flush_if_due() is False
        clock.value = 5
        assert await w.flush_if_due() is True
        assert await w.flush_if_due() is False
        await w.add("y")
        assert await w.flush_now() is True
        assert batches == [["x"], ["y"]]
        assert w.flushed == 2
    run(scenario())


def test_batch_size_one_flushes_every_item():
    async def scenario():
        flush, batches = recorder()
        w = BatchWriter(flush, 1, 100, Clock())
        for i in range(3):
            await w.add(i)
        assert batches == [[0], [1], [2]]
        assert w.flushed == 3
    run(scenario())


def test_items_added_during_a_flush_go_to_the_next_batch():
    async def scenario():
        flush, batches = recorder(delay=0.01)
        w = BatchWriter(flush, 2, 100, Clock())
        await w.add("a")
        task = asyncio.create_task(w.add("b"))
        await asyncio.sleep(0.001)
        await w.add("c")
        assert w.pending == 1
        await task
        await w.flush_now()
        assert batches == [["a", "b"], ["c"]]
    run(scenario())


def test_pending_and_flushed_counters():
    async def scenario():
        flush, _ = recorder()
        w = BatchWriter(flush, 3, 100, Clock())
        assert w.pending == 0 and w.flushed == 0
        await w.add(1)
        await w.add(2)
        assert w.pending == 2 and w.flushed == 0
        await w.add(3)
        assert w.pending == 0 and w.flushed == 1
    run(scenario())


def test_interval_restarts_after_a_flush():
    async def scenario():
        flush, batches = recorder()
        clock = Clock()
        w = BatchWriter(flush, 10, 5, clock)
        await w.add(1)
        clock.value = 5
        await w.add(2)
        assert batches == [[1, 2]]
        await w.add(3)
        clock.value = 9
        assert await w.flush_if_due() is False
        clock.value = 10
        assert await w.flush_if_due() is True
        assert batches == [[1, 2], [3]]
    run(scenario())
