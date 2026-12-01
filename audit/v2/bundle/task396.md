# task396: Async Batch Writer with Interval Flush

## Description

Implement class BatchWriter(flush: Callable[[list], Awaitable[None]], batch_size: int, flush_interval: float, clock: Callable[[], float]). flush must be callable (TypeError), batch_size an int >= 1 and flush_interval a finite number > 0, both with bool excluded and NaN and infinity rejected (ValueError). async add(item) -> None appends item to the current batch; when the batch then holds batch_size items it is flushed at once; otherwise, when clock() minus the time the first item of the current batch was added is at least flush_interval, the batch is flushed. async flush_if_due() -> bool flushes the current batch when it is non-empty and that interval has elapsed, and returns whether a flush happened. async flush_now() -> bool flushes any non-empty batch and returns whether it did. async close() -> None flushes the remainder and marks the writer closed; add after close raises RuntimeError. A flush calls flush(items) with a new list of the batched items in insertion order and clears the batch before awaiting, so items added while a flush is awaiting go to the next batch. Flushes never overlap: they are serialized with an asyncio.Lock, and the batches reach flush in the order they were formed. pending -> int is the number of items in the current batch and flushed -> int the number of batches flushed so far. Example: with batch_size 3, flush_interval 5, and a clock at 0, adding 'a', 'b', 'c' produces one flush with ['a', 'b', 'c']; adding 'd' at clock 0 and 'e' at clock 5 produces a flush with ['d', 'e'] because the interval since 'd' has elapsed; close() with an empty batch calls flush nothing.

## Reference solution (src/solution.py)

```python
import asyncio
import math


class BatchWriter:
    def __init__(self, flush, batch_size: int, flush_interval: float, clock):
        if not callable(flush):
            raise TypeError("flush must be callable")
        if isinstance(batch_size, bool) or not isinstance(batch_size, int) or batch_size < 1:
            raise ValueError("batch_size must be an int >= 1")
        if (isinstance(flush_interval, bool) or not isinstance(flush_interval, (int, float))
                or not math.isfinite(flush_interval) or flush_interval <= 0):
            raise ValueError("flush_interval must be a positive number")
        self._flush = flush
        self._batch_size = batch_size
        self._interval = flush_interval
        self._clock = clock
        self._batch = []
        self._first_at = None
        self._lock = asyncio.Lock()
        self._closed = False
        self._flushed = 0

    @property
    def pending(self) -> int:
        return len(self._batch)

    @property
    def flushed(self) -> int:
        return self._flushed

    def _due(self) -> bool:
        return bool(self._batch) and self._clock() - self._first_at >= self._interval

    async def _do_flush(self) -> bool:
        if not self._batch:
            return False
        items = self._batch
        self._batch = []
        self._first_at = None
        async with self._lock:
            await self._flush(items)
            self._flushed += 1
        return True

    async def add(self, item) -> None:
        if self._closed:
            raise RuntimeError("writer is closed")
        if not self._batch:
            self._first_at = self._clock()
        self._batch.append(item)
        if len(self._batch) >= self._batch_size or self._due():
            await self._do_flush()

    async def flush_if_due(self) -> bool:
        if self._due():
            return await self._do_flush()
        return False

    async def flush_now(self) -> bool:
        return await self._do_flush()

    async def close(self) -> None:
        self._closed = True
        await self._do_flush()
```

## Full test suite (tests/test_solution.py)

```python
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
```
