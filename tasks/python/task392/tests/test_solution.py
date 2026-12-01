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
