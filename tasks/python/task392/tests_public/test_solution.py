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


def test_empty_sources_return_empty_list():
    assert asyncio.run(gather_events([], 1)) == []
    assert asyncio.run(gather_events([], 0.5, limit=3)) == []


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


def test_timeout_returns_items_collected_so_far():
    fast_then_stuck = timed([(0, "p"), (0, "q"), (5, "never")])
    t0 = time.perf_counter()
    result = asyncio.run(gather_events([fast_then_stuck], 0.02))
    assert result == ["p", "q"]
    assert time.perf_counter() - t0 < 1


def test_arrival_order_across_staggered_sources():
    a = timed([(0, "a1"), (0.03, "a2")])
    b = timed([(0.015, "b1"), (0.03, "b2")])
    c = timed([(0.0075, "c1")])
    assert asyncio.run(gather_events([a, b, c], 1)) == ["a1", "c1", "b1", "a2", "b2"]


def test_sources_are_closed_on_timeout():
    closed = []
    a = tracked([(0, "a"), (5, "late")], closed, "A")
    b = tracked([(5, "b")], closed, "B")
    result = asyncio.run(gather_events([a, b], 0.02))
    assert result == ["a"]
    assert sorted(closed) == ["A", "B"]


def test_limit_at_or_above_total_returns_everything():
    assert asyncio.run(gather_events([timed([(0, 1), (0, 2)])], 1, limit=2)) == [1, 2]
    assert asyncio.run(gather_events([timed([(0, 1), (0, 2)])], 1, limit=10)) == [1, 2]


def test_limit_one_returns_first_source_first_item():
    a = timed([(0, "x"), (0, "x2")])
    b = timed([(0, "y")])
    assert asyncio.run(gather_events([a, b], 1, limit=1)) == ["x"]
