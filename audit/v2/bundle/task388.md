# task388: Async Pipeline with Backpressure

## Description

Implement async def run_pipeline(source: AsyncIterable[Any], stages: list[Callable[[Any], Awaitable[Any]]], buffer: int) -> list. The function raises ValueError unless buffer is an int (a bool does not count) greater than 0, and raises TypeError when any element of stages is not callable; both checks happen before anything is read from source. When stages is empty, the function returns every item of source as a list in order. Otherwise it builds len(stages) + 1 queues, each an asyncio.Queue with maxsize equal to buffer, and starts one reader task that puts every source item into the first queue, one worker task per stage that repeatedly takes an item from its input queue, awaits stage(item), and puts the result into its output queue, and one collector task that gathers the last queue into the result list. Because every stage has exactly one worker, the outputs come back in the same order as the inputs, and because every queue is bounded, a fast stage can never be more than buffer items ahead of the next stage plus the one result it is waiting to put. End of input is signaled with a private sentinel object that is not None, so None is a valid item and a valid stage result. When source or any stage raises an exception, every pipeline task is cancelled and awaited before the same exception is raised from run_pipeline, so no task is left running. Example: with a source that yields 1, 2, 3, stages [double, add_one] where double returns 2 * x and add_one returns x + 1, and buffer 2, the result is [3, 5, 7].

## Reference solution (src/solution.py)

```python
import asyncio
from typing import Any, AsyncIterable, Awaitable, Callable

_DONE = object()


async def _read(source: AsyncIterable[Any], out: asyncio.Queue) -> None:
    async for item in source:
        await out.put(item)
    await out.put(_DONE)


async def _work(stage: Callable[[Any], Awaitable[Any]], inp: asyncio.Queue, out: asyncio.Queue) -> None:
    while True:
        item = await inp.get()
        if item is _DONE:
            await out.put(_DONE)
            return
        await out.put(await stage(item))


async def _collect(inp: asyncio.Queue, results: list) -> None:
    while True:
        item = await inp.get()
        if item is _DONE:
            return
        results.append(item)


async def run_pipeline(
    source: AsyncIterable[Any],
    stages: list[Callable[[Any], Awaitable[Any]]],
    buffer: int,
) -> list:
    if isinstance(buffer, bool) or not isinstance(buffer, int) or buffer <= 0:
        raise ValueError("buffer must be a positive int")
    stages = list(stages)
    for stage in stages:
        if not callable(stage):
            raise TypeError("every stage must be callable")
    if not stages:
        return [item async for item in source]
    queues = [asyncio.Queue(maxsize=buffer) for _ in range(len(stages) + 1)]
    results: list = []
    tasks = [asyncio.create_task(_read(source, queues[0]))]
    for index, stage in enumerate(stages):
        tasks.append(asyncio.create_task(_work(stage, queues[index], queues[index + 1])))
    tasks.append(asyncio.create_task(_collect(queues[-1], results)))
    try:
        await asyncio.gather(*tasks)
    except BaseException:
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        raise
    return results
```

## Full test suite (tests/test_solution.py)

```python
import asyncio

import pytest

from src.solution import run_pipeline


async def agen(items):
    for item in items:
        yield item


async def double(x):
    return 2 * x


async def add_one(x):
    return x + 1


def test_example_from_description():
    result = asyncio.run(run_pipeline(agen([1, 2, 3]), [double, add_one], 2))
    assert result == [3, 5, 7]


def test_empty_stages_returns_items_in_order():
    result = asyncio.run(run_pipeline(agen(["a", None, 3]), [], 1))
    assert result == ["a", None, 3]


def test_invalid_buffer_raises_value_error():
    for bad in (0, -1, True, 1.5, "2", None):
        with pytest.raises(ValueError):
            asyncio.run(run_pipeline(agen([1]), [double], bad))


def test_non_callable_stage_raises_type_error_before_reading_source():
    read = []

    async def source():
        read.append(1)
        yield 1

    with pytest.raises(TypeError):
        asyncio.run(run_pipeline(source(), [double, 5], 2))
    assert read == []


def test_empty_source_returns_empty_list():
    assert asyncio.run(run_pipeline(agen([]), [double, add_one], 3)) == []
    assert asyncio.run(run_pipeline(agen([]), [], 3)) == []


def test_single_item_single_stage():
    assert asyncio.run(run_pipeline(agen([21]), [double], 1)) == [42]


def test_order_is_preserved_with_variable_stage_delays():
    async def slow_first(x):
        await asyncio.sleep(0.002 * (x % 3))
        return x * 10

    async def slow_second(x):
        await asyncio.sleep(0.002 * ((x // 10) % 2))
        return x + 1

    items = list(range(12))
    result = asyncio.run(run_pipeline(agen(items), [slow_first, slow_second], 2))
    assert result == [x * 10 + 1 for x in items]


def test_backpressure_bounds_items_in_flight_between_stages():
    buffer = 2
    in_flight = {"now": 0, "max": 0}

    async def producer(x):
        in_flight["now"] += 1
        in_flight["max"] = max(in_flight["max"], in_flight["now"])
        return x

    async def consumer(x):
        in_flight["now"] -= 1
        await asyncio.sleep(0.001)
        return x

    result = asyncio.run(run_pipeline(agen(list(range(12))), [producer, consumer], buffer))
    assert result == list(range(12))
    assert in_flight["max"] <= buffer + 1
    assert in_flight["max"] >= 1
    assert in_flight["now"] == 0


def test_stage_exception_propagates_and_no_task_is_left_running():
    async def failing(x):
        if x == 6:
            raise ValueError("boom")
        await asyncio.sleep(0.001)
        return x

    async def main():
        with pytest.raises(ValueError, match="boom"):
            await run_pipeline(agen(range(10)), [double, failing], 2)
        await asyncio.sleep(0)
        others = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]
        return others

    assert asyncio.run(main()) == []


def test_none_items_pass_through_every_stage():
    async def keep(x):
        return x

    async def to_none(x):
        return None

    assert asyncio.run(run_pipeline(agen([None, 1, None]), [keep], 1)) == [None, 1, None]
    assert asyncio.run(run_pipeline(agen([1, 2]), [to_none, keep], 1)) == [None, None]


def test_exception_in_first_of_three_stages():
    seen = []

    async def first(x):
        if x == 1:
            raise KeyError("first")
        return x

    async def record(x):
        seen.append(x)
        return x

    with pytest.raises(KeyError):
        asyncio.run(run_pipeline(agen([0, 1, 2]), [first, record, double], 1))
    assert seen in ([], [0])


def test_buffer_one_handles_many_items():
    items = list(range(60))
    result = asyncio.run(run_pipeline(agen(items), [double, add_one, double], 1))
    assert result == [(2 * x + 1) * 2 for x in items]


def test_each_stage_sees_every_item_once_in_order():
    log = {"a": [], "b": []}

    async def stage_a(x):
        log["a"].append(x)
        return x + 100

    async def stage_b(x):
        log["b"].append(x)
        return x - 100

    result = asyncio.run(run_pipeline(agen([5, 6, 7]), [stage_a, stage_b], 4))
    assert result == [5, 6, 7]
    assert log == {"a": [5, 6, 7], "b": [105, 106, 107]}


def test_source_exception_propagates():
    async def broken_source():
        yield 1
        yield 2
        raise RuntimeError("source failed")

    with pytest.raises(RuntimeError, match="source failed"):
        asyncio.run(run_pipeline(broken_source(), [double], 2))


def test_failure_while_another_stage_is_busy_raises_the_original_error():
    async def slow(x):
        await asyncio.sleep(0.05)
        return x

    async def failing(x):
        raise ValueError("boom")

    async def main():
        with pytest.raises(ValueError, match="boom"):
            await run_pipeline(agen(range(5)), [slow, failing], 2)
        await asyncio.sleep(0)
        return [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]

    assert asyncio.run(main()) == []
```
