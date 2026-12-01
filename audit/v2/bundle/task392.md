# task392: Async Event Aggregator with Timeout

## Description

Implement async def gather_events(sources: list[AsyncIterable[Any]], timeout: float, limit: int | None = None) -> list. The function raises ValueError unless timeout is a finite int or float (a bool, NaN, or infinity does not count) greater than 0, raises ValueError unless limit is None or an int (not a bool) greater than 0, and raises TypeError when any source lacks an __aiter__ method; the checks happen before any source is started. It then starts one task per source, in list order, that iterates the source and appends each item to a shared result list in the order the items arrive, and it waits for the whole collection with asyncio.wait_for(..., timeout). Collection ends when every source is exhausted, when the result list reaches limit items (the task that appended the limit-th item cancels the other tasks, so no more items are appended), or when the timeout expires, in which case the items collected so far are returned and no exception is raised. On every early stop the source tasks are cancelled and awaited before the function returns, and every source iterator that has an aclose method is closed by its task, including the source whose item reached the limit, so an async generator source runs its finally block before gather_events returns and no task is left running. When a source raises an exception other than cancellation, the other tasks are cancelled and awaited and that exception is raised from gather_events. When sources is empty the result is []. Example: with source A that yields 'a1' at once and 'a2' after sleeping 0.02 seconds, source B that yields 'b1' after sleeping 0.01 seconds, timeout 1, and no limit, the result is ['a1', 'b1', 'a2'].

## Reference solution (src/solution.py)

```python
import asyncio
import math
from typing import Any, AsyncIterable


async def gather_events(
    sources: list[AsyncIterable[Any]],
    timeout: float,
    limit: int | None = None,
) -> list:
    if (isinstance(timeout, bool) or not isinstance(timeout, (int, float))
            or not math.isfinite(timeout) or timeout <= 0):
        raise ValueError("timeout must be a finite positive number")
    if limit is not None and (isinstance(limit, bool) or not isinstance(limit, int) or limit <= 0):
        raise ValueError("limit must be None or a positive int")
    sources = list(sources)
    for source in sources:
        if not hasattr(source, "__aiter__"):
            raise TypeError("every source must be an async iterable")
    results: list = []
    tasks: list[asyncio.Task] = []
    errors: list[BaseException] = []

    def cancel_others() -> None:
        current = asyncio.current_task()
        for task in tasks:
            if task is not current:
                task.cancel()

    async def consume(source: AsyncIterable[Any]) -> None:
        iterator = source.__aiter__()
        try:
            while True:
                try:
                    item = await iterator.__anext__()
                except StopAsyncIteration:
                    return
                results.append(item)
                if limit is not None and len(results) >= limit:
                    cancel_others()
                    return
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            errors.append(exc)
            cancel_others()
        finally:
            aclose = getattr(iterator, "aclose", None)
            if aclose is not None:
                await aclose()

    tasks.extend(asyncio.create_task(consume(source)) for source in sources)
    try:
        await asyncio.wait_for(asyncio.gather(*tasks, return_exceptions=True), timeout)
    except asyncio.TimeoutError:
        pass
    finally:
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
    if errors:
        raise errors[0]
    return results
```

## Full test suite (tests/test_solution.py)

```python
import asyncio
import time

import pytest

from src.solution import gather_events


async def timed(items):
    for delay, item in items:
        if delay:
            await asyncio.sleep(delay)
        yield item


async def tracked(items, closed, name):
    try:
        async for item in timed(items):
            yield item
    finally:
        closed.append(name)


async def forever(prefix, delay=0.005):
    n = 0
    while True:
        yield f"{prefix}{n}"
        n += 1
        await asyncio.sleep(delay)


def test_example_from_description():
    a = timed([(0, "a1"), (0.02, "a2")])
    b = timed([(0.01, "b1")])
    assert asyncio.run(gather_events([a, b], 1)) == ["a1", "b1", "a2"]


def test_empty_sources_return_empty_list():
    assert asyncio.run(gather_events([], 1)) == []
    assert asyncio.run(gather_events([], 0.5, limit=3)) == []


def test_invalid_timeout_raises_value_error():
    for bad in (0, -1, True, "1", None):
        with pytest.raises(ValueError):
            asyncio.run(gather_events([timed([(0, 1)])], bad))


def test_invalid_limit_and_source_raise():
    for bad in (0, -1, True, 1.5, "2"):
        with pytest.raises(ValueError):
            asyncio.run(gather_events([timed([(0, 1)])], 1, limit=bad))
    started = []

    async def source():
        started.append(1)
        yield 1

    with pytest.raises(TypeError):
        asyncio.run(gather_events([source(), [1, 2]], 1))
    assert started == []


def test_limit_stops_collection_early():
    result = asyncio.run(gather_events([forever("x"), forever("y")], 1, limit=3))
    assert len(result) == 3
    assert result[:2] == ["x0", "y0"]
    assert result[2] in ("x1", "y1")


def test_timeout_returns_items_collected_so_far():
    fast_then_stuck = timed([(0, "p"), (0, "q"), (5, "never")])
    t0 = time.perf_counter()
    result = asyncio.run(gather_events([fast_then_stuck], 0.02))
    assert result == ["p", "q"]
    assert time.perf_counter() - t0 < 1


def test_single_source_is_drained_in_order():
    source = timed([(0, 1), (0.005, 2), (0, 3), (0.005, 4)])
    assert asyncio.run(gather_events([source], 1)) == [1, 2, 3, 4]


def test_arrival_order_across_staggered_sources():
    a = timed([(0, "a1"), (0.03, "a2")])
    b = timed([(0.015, "b1"), (0.03, "b2")])
    c = timed([(0.0075, "c1")])
    assert asyncio.run(gather_events([a, b, c], 1)) == ["a1", "c1", "b1", "a2", "b2"]


def test_sources_are_closed_when_limit_is_reached():
    closed = []
    a = tracked([(0, "a"), (0.01, "a2"), (0.01, "a3")], closed, "A")
    b = tracked([(0.002, "b"), (0.01, "b2")], closed, "B")
    result = asyncio.run(gather_events([a, b], 1, limit=2))
    assert result == ["a", "b"]
    assert sorted(closed) == ["A", "B"]


def test_sources_are_closed_on_timeout():
    closed = []
    a = tracked([(0, "a"), (5, "late")], closed, "A")
    b = tracked([(5, "b")], closed, "B")
    result = asyncio.run(gather_events([a, b], 0.02))
    assert result == ["a"]
    assert sorted(closed) == ["A", "B"]


def test_source_exception_propagates_and_others_are_closed():
    closed = []

    async def broken():
        yield "ok"
        await asyncio.sleep(0.005)
        raise KeyError("broken")

    other = tracked([(0, "o"), (5, "late")], closed, "O")
    with pytest.raises(KeyError):
        asyncio.run(gather_events([broken(), other], 1))
    assert closed == ["O"]


def test_limit_at_or_above_total_returns_everything():
    assert asyncio.run(gather_events([timed([(0, 1), (0, 2)])], 1, limit=2)) == [1, 2]
    assert asyncio.run(gather_events([timed([(0, 1), (0, 2)])], 1, limit=10)) == [1, 2]


def test_no_task_is_left_running_after_return():
    async def main():
        result = await gather_events([forever("z")], 0.02, limit=100)
        await asyncio.sleep(0)
        leftover = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]
        return result, leftover

    result, leftover = asyncio.run(main())
    assert leftover == []
    assert result[0] == "z0"
    assert len(result) >= 1


def test_limit_one_returns_first_source_first_item():
    a = timed([(0, "x"), (0, "x2")])
    b = timed([(0, "y")])
    assert asyncio.run(gather_events([a, b], 1, limit=1)) == ["x"]


def test_the_source_that_reached_the_limit_is_closed_before_the_function_returns():
    async def scenario():
        closed = []
        a = tracked([(0, "a"), (0.01, "a2")], closed, "A")
        b = tracked([(0.002, "b"), (0.05, "b2")], closed, "B")
        result = await gather_events([a, b], 1, limit=2)
        assert result == ["a", "b"]
        # checked inside the running loop: the source that produced the limit-th
        # item (B) was closed by its own task, not by loop shutdown
        assert sorted(closed) == ["A", "B"]
        with pytest.raises(ValueError):
            await gather_events([], float("nan"))
    asyncio.run(scenario())
```
