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


def test_empty_stages_returns_items_in_order():
    result = asyncio.run(run_pipeline(agen(["a", None, 3]), [], 1))
    assert result == ["a", None, 3]


def test_non_callable_stage_raises_type_error_before_reading_source():
    read = []

    async def source():
        read.append(1)
        yield 1

    with pytest.raises(TypeError):
        asyncio.run(run_pipeline(source(), [double, 5], 2))
    assert read == []


def test_single_item_single_stage():
    assert asyncio.run(run_pipeline(agen([21]), [double], 1)) == [42]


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


def test_none_items_pass_through_every_stage():
    async def keep(x):
        return x

    async def to_none(x):
        return None

    assert asyncio.run(run_pipeline(agen([None, 1, None]), [keep], 1)) == [None, 1, None]
    assert asyncio.run(run_pipeline(agen([1, 2]), [to_none, keep], 1)) == [None, None]


def test_buffer_one_handles_many_items():
    items = list(range(60))
    result = asyncio.run(run_pipeline(agen(items), [double, add_one, double], 1))
    assert result == [(2 * x + 1) * 2 for x in items]


def test_source_exception_propagates():
    async def broken_source():
        yield 1
        yield 2
        raise RuntimeError("source failed")

    with pytest.raises(RuntimeError, match="source failed"):
        asyncio.run(run_pipeline(broken_source(), [double], 2))
