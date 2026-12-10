import asyncio

import pytest

from src.solution import gather_events


async def timed(items):
    for delay, item in items:
        if delay:
            await asyncio.sleep(delay)
        yield item


class Feed:
    """A source that is its own iterator, is not a generator, and has an aclose method.

    It gives one item at once and then waits for 3 seconds."""

    def __init__(self, first):
        self.first = first
        self.sent = False
        self.closed = False

    def __aiter__(self):
        return self

    async def __anext__(self):
        if not self.sent:
            self.sent = True
            return self.first
        await asyncio.sleep(3)
        raise StopAsyncIteration

    async def aclose(self):
        self.closed = True


def test_rule05_infinite_timeout_raises_value_error():
    """Rule 5: or infinity does not count"""
    with pytest.raises(ValueError):
        asyncio.run(gather_events([timed([(0, "only")])], float("inf")))


def test_rule07_limit_that_is_not_an_int_raises_value_error():
    """Rule 7: raises ValueError unless limit is None or an int"""
    for bad in (2.5, 2.0, "3"):
        with pytest.raises(ValueError):
            asyncio.run(gather_events([timed([(0, "u"), (0, "v")])], 1, limit=bad))


def test_rule08_bool_limit_raises_value_error():
    """Rule 8: (not a bool)"""
    with pytest.raises(ValueError):
        asyncio.run(gather_events([timed([(0, "u"), (0, "v")])], 2, True))


def test_rule09_limit_must_be_greater_than_zero():
    """Rule 9: unless limit is [...] greater than 0"""
    for bad in (0, -5):
        with pytest.raises(ValueError):
            asyncio.run(gather_events([timed([(0, "u"), (0, "v")])], 2, limit=bad))


def test_rule10_source_without_aiter_raises_type_error():
    """Rule 10: and raises TypeError when any source lacks an __aiter__ method"""
    with pytest.raises(TypeError):
        asyncio.run(gather_events([iter([1, 2])], 1))
    with pytest.raises(TypeError):
        asyncio.run(gather_events([timed([(0, "u")]), 7], 1))
    with pytest.raises(TypeError):
        asyncio.run(gather_events([None, timed([(0, "u")])], 1))


def test_rule11_no_source_is_started_when_a_check_fails():
    """Rule 11: the checks happen before any source is started"""
    started = []

    async def recording(name):
        started.append(name)
        yield name

    with pytest.raises(TypeError):
        asyncio.run(gather_events([recording("a"), recording("b"), object()], 1))
    assert started == []
    with pytest.raises(ValueError):
        asyncio.run(gather_events([recording("c")], -1))
    assert started == []
    with pytest.raises(ValueError):
        asyncio.run(gather_events([recording("d")], 1, limit=0))
    assert started == []


def test_rule14_collection_ends_when_the_timeout_expires():
    """Rule 14: it waits for the whole collection with asyncio.wait_for(..., timeout) [...] or when the timeout expires"""
    stuck = timed([(0, "early"), (3, "late")])
    result = asyncio.run(gather_events([stuck], 0.05))
    assert "late" not in result
    steady = timed([(0.01, n) for n in range(40)])
    result = asyncio.run(gather_events([steady], 0.05))
    assert len(result) < 40


def test_rule21_iterator_with_aclose_is_closed_on_an_early_stop():
    """Rule 21: every source iterator that has an aclose method is closed by its task [...] so an async generator source runs its finally block before gather_events returns"""

    async def stopped_by_timeout():
        feed = Feed("f1")
        await gather_events([feed], 0.05)
        return feed.closed

    async def stopped_by_limit_of_another_source():
        feed = Feed("g1")
        await gather_events([feed, timed([(0.01, "t1")])], 1, limit=2)
        return feed.closed

    assert asyncio.run(stopped_by_timeout()) is True
    assert asyncio.run(stopped_by_limit_of_another_source()) is True


def test_rule23_other_tasks_are_cancelled_and_awaited_when_a_source_raises():
    """Rule 23: When a source raises an exception other than cancellation, the other tasks are cancelled and awaited"""
    pulled = []

    async def slow():
        pulled.append("s1")
        yield "s1"
        await asyncio.sleep(2)
        pulled.append("s2")
        yield "s2"

    async def failing():
        yield "f1"
        raise LookupError("stop")

    async def scenario():
        with pytest.raises(LookupError):
            await gather_events([slow(), failing()], 5)
        await asyncio.sleep(0)
        return [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]

    leftover = asyncio.run(scenario())
    assert leftover == []
    assert "s2" not in pulled


def test_rule25_no_sources_give_an_empty_list():
    """Rule 25: When sources is empty the result is []"""
    assert asyncio.run(gather_events([], 0.1)) == []
    assert asyncio.run(gather_events([], 0.25, limit=1)) == []
    assert asyncio.run(gather_events([], 0.5, None)) == []
