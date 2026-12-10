import asyncio

import pytest

from src.solution import BatchWriter


class Clock:
    def __init__(self, value=0.0):
        self.value = value

    def __call__(self):
        return self.value


def recorder():
    batches = []

    async def flush(items):
        batches.append(items)
    return flush, batches


def run(coro):
    return asyncio.run(coro)


def test_rule01_flush_that_is_not_callable_raises_type_error():
    """Rule 1: flush must be callable (TypeError)"""
    async def scenario():
        for bad in (None, 42, ["not", "callable"]):
            with pytest.raises(TypeError):
                BatchWriter(bad, 2, 1.0, Clock())
    run(scenario())


def test_rule02_batch_size_must_be_an_int_of_at_least_one():
    """Rule 2: batch_size an int >= 1 [...] (ValueError)"""
    async def scenario():
        flush, _ = recorder()
        for bad in (0, -4, 1.5, "3", None):
            with pytest.raises(ValueError):
                BatchWriter(flush, bad, 1.0, Clock())
    run(scenario())


def test_rule03_flush_interval_must_be_a_number_above_zero():
    """Rule 3: flush_interval a finite number > 0 [...] (ValueError)"""
    async def scenario():
        flush, _ = recorder()
        for bad in (0, 0.0, -2.5, "5", None):
            with pytest.raises(ValueError):
                BatchWriter(flush, 2, bad, Clock())
    run(scenario())


def test_rule04_bool_is_rejected_for_both_arguments():
    """Rule 4: both with bool excluded"""
    async def scenario():
        flush, _ = recorder()
        with pytest.raises(ValueError):
            BatchWriter(flush, True, 2.5, Clock())
        with pytest.raises(ValueError):
            BatchWriter(flush, 4, True, Clock())
    run(scenario())


def test_rule05_nan_interval_is_rejected():
    """Rule 5: NaN [...] rejected"""
    async def scenario():
        flush, _ = recorder()
        for bad in (float("nan"), -float("nan")):
            with pytest.raises(ValueError):
                BatchWriter(flush, 4, bad, Clock())
    run(scenario())


def test_rule06_infinite_interval_is_rejected():
    """Rule 6: and infinity rejected"""
    async def scenario():
        flush, _ = recorder()
        for bad in (float("inf"), -float("inf")):
            with pytest.raises(ValueError):
                BatchWriter(flush, 4, bad, Clock())
    run(scenario())


def test_rule07_add_returns_none():
    """Rule 7: async add(item) -> None"""
    async def scenario():
        flush, _ = recorder()
        w = BatchWriter(flush, 2, 10.0, Clock())
        assert await w.add("p") is None
        assert await w.add("q") is None
    run(scenario())


def test_rule16_flush_now_does_not_flush_an_empty_batch():
    """Rule 16: any non-empty batch"""
    async def scenario():
        flush, batches = recorder()
        w = BatchWriter(flush, 2, 10.0, Clock())
        await w.flush_now()
        assert batches == []
        await w.add(1)
        await w.add(2)
        await w.flush_now()
        assert batches == [[1, 2]]
    run(scenario())


def test_rule17_flush_now_returns_whether_it_flushed():
    """Rule 17: and returns whether it did"""
    async def scenario():
        flush, _ = recorder()
        w = BatchWriter(flush, 5, 60.0, Clock())
        assert await w.flush_now() is False
        await w.add("m")
        await w.add("n")
        assert await w.flush_now() is True
        assert await w.flush_now() is False
    run(scenario())


def test_rule18_close_returns_none():
    """Rule 18: async close() -> None"""
    async def scenario():
        flush, _ = recorder()
        w = BatchWriter(flush, 5, 60.0, Clock())
        await w.add("r")
        assert await w.close() is None
        empty = BatchWriter(flush, 5, 60.0, Clock())
        assert await empty.close() is None
    run(scenario())
