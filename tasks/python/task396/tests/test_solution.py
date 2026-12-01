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


def test_worked_example():
    async def scenario():
        flush, batches = recorder()
        clock = Clock()
        w = BatchWriter(flush, 3, 5, clock)
        for item in "abc":
            await w.add(item)
        assert batches == [["a", "b", "c"]]
        await w.add("d")
        clock.value = 5
        await w.add("e")
        assert batches == [["a", "b", "c"], ["d", "e"]]
        await w.close()
        assert batches == [["a", "b", "c"], ["d", "e"]]
        assert w.flushed == 2 and w.pending == 0
    run(scenario())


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


def test_interval_measured_from_first_item_of_current_batch():
    async def scenario():
        flush, batches = recorder()
        clock = Clock()
        w = BatchWriter(flush, 10, 5, clock)
        await w.add(1)
        clock.value = 3
        await w.add(2)
        clock.value = 4.9
        await w.add(3)
        assert batches == [] and w.pending == 3
        clock.value = 5
        await w.add(4)
        assert batches == [[1, 2, 3, 4]]
        await w.add(5)
        clock.value = 9
        await w.add(6)
        assert batches == [[1, 2, 3, 4]]
        clock.value = 10
        assert await w.flush_if_due() is True
        assert batches == [[1, 2, 3, 4], [5, 6]]
    run(scenario())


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


def test_close_flushes_remainder_and_blocks_add():
    async def scenario():
        flush, batches = recorder()
        w = BatchWriter(flush, 10, 5, Clock())
        await w.add(1)
        await w.close()
        assert batches == [[1]]
        with pytest.raises(RuntimeError):
            await w.add(2)
        await w.close()
        assert batches == [[1]]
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


def test_flushes_are_serialized_and_ordered():
    async def scenario():
        active = [0]
        peak = [0]
        batches = []

        async def flush(items):
            active[0] += 1
            peak[0] = max(peak[0], active[0])
            await asyncio.sleep(0.005)
            batches.append(items)
            active[0] -= 1

        w = BatchWriter(flush, 2, 100, Clock())
        await asyncio.gather(*(w.add(i) for i in range(6)))
        assert peak[0] == 1
        assert batches == [[0, 1], [2, 3], [4, 5]]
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


def test_flush_receives_a_fresh_list():
    async def scenario():
        seen = []

        async def flush(items):
            seen.append(items)
            items.append("mutated")

        w = BatchWriter(flush, 2, 100, Clock())
        await w.add(1)
        await w.add(2)
        await w.add(3)
        assert w.pending == 1
        await w.flush_now()
        assert seen[0] == [1, 2, "mutated"] and seen[1] == [3, "mutated"]
        assert seen[0] is not seen[1]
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


def test_flush_exception_propagates_and_batch_is_not_retained():
    async def scenario():
        async def flush(items):
            raise IOError("disk")

        w = BatchWriter(flush, 1, 100, Clock())
        with pytest.raises(IOError):
            await w.add("x")
        assert w.pending == 0 and w.flushed == 0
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


def test_flush_interval_of_one_or_less_is_accepted():
    async def scenario():
        flush, batches = recorder()
        clock = Clock()
        w = BatchWriter(flush, 10, 1, clock)
        await w.add("a")
        clock.value = 1
        await w.add("b")
        assert batches == [["a", "b"]]
        BatchWriter(flush, 10, 0.5, clock)
    run(scenario())
