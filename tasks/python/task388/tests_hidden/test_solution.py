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


def test_invalid_buffer_raises_value_error():
    for bad in (0, -1, True, 1.5, "2", None):
        with pytest.raises(ValueError):
            asyncio.run(run_pipeline(agen([1]), [double], bad))


def test_empty_source_returns_empty_list():
    assert asyncio.run(run_pipeline(agen([]), [double, add_one], 3)) == []
    assert asyncio.run(run_pipeline(agen([]), [], 3)) == []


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
