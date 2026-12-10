import asyncio

import pytest

from src.solution import gather_limited


async def _after(steps, value):
    for _ in range(steps):
        await asyncio.sleep(0)
    return value


def test_rule03_results_keep_input_order_when_later_inputs_finish_first():
    """Rule 3: in the same order as the input regardless of the order in which they finish"""
    out = asyncio.run(gather_limited([_after(9, "p"), _after(1, "q"), _after(5, "r")], 3))
    assert out == ["p", "q", "r"]
    out = asyncio.run(gather_limited([_after(8, "a"), _after(1, "b"), _after(1, "c")], 2))
    assert out == ["a", "b", "c"]


def test_rule05_task_element_is_awaited_for_its_result():
    """Rule 5: an element that is already running, such as a Task, is awaited for its result"""

    async def all_tasks():
        tasks = [asyncio.ensure_future(_after(2, value)) for value in (10, 20, 30, 40)]
        await asyncio.sleep(0)
        return await gather_limited(tasks, 2)

    assert asyncio.run(all_tasks()) == [10, 20, 30, 40]

    async def one_task_between_coroutines():
        task = asyncio.ensure_future(_after(2, "task"))
        await asyncio.sleep(0)
        return await gather_limited([_after(1, "first"), task, _after(1, "last")], 2)

    assert asyncio.run(one_task_between_coroutines()) == ["first", "task", "last"]


def test_rule06_negative_limit_raises_value_error():
    """Rule 6: limit < 1 raises ValueError"""
    for limit in (-1, -5):
        coros = [_after(1, "x"), _after(1, "y")]
        with pytest.raises(ValueError):
            asyncio.run(gather_limited(coros, limit))
        for coro in coros:
            coro.close()


def test_rule07_nothing_is_started_when_limit_is_below_one():
    """Rule 7: before anything is started"""
    started = []

    async def work(name):
        started.append(name)
        await asyncio.sleep(0)
        return name

    coros = [work("a"), work("b"), work("c")]
    with pytest.raises(ValueError):
        asyncio.run(gather_limited(coros, -1))
    assert started == []
    for coro in coros:
        coro.close()


def test_rule11_cancelled_awaitable_has_finished_when_the_exception_arrives():
    """Rule 11: all of that cancellation is awaited"""
    events = []

    async def slow():
        try:
            for _ in range(1000):
                await asyncio.sleep(0)
        except asyncio.CancelledError:
            events.append("slow was cancelled")
            raise

    async def fail():
        await asyncio.sleep(0)
        raise KeyError("k")

    async def main():
        try:
            await gather_limited([slow(), fail()], 2)
        except KeyError:
            return list(events)
        return None

    assert asyncio.run(main()) == ["slow was cancelled"]


def test_rule13_exception_that_happened_first_is_raised():
    """Rule 13: in completion order"""

    async def fails_when_cancelled():
        try:
            for _ in range(1000):
                await asyncio.sleep(0)
        except asyncio.CancelledError:
            raise RuntimeError("raised while being cancelled")

    async def fails_first():
        await asyncio.sleep(0)
        raise ValueError("first")

    with pytest.raises(ValueError):
        asyncio.run(gather_limited([fails_when_cancelled(), fails_first()], 2))
