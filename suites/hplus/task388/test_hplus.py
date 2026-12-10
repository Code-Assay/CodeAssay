import asyncio

import pytest

from src.solution import run_pipeline


async def agen(items):
    for item in items:
        yield item


async def triple(x):
    return 3 * x


async def to_text(x):
    return str(x)


def test_rule04_stage_that_is_not_callable_raises_type_error():
    """Rule 4: raises TypeError when any element of stages is not callable"""
    for stages in ([None], ["triple"], [triple, 3.5, to_text]):
        with pytest.raises(TypeError):
            asyncio.run(run_pipeline(agen([1, 2]), stages, 3))


def test_rule05_checks_happen_before_the_source_is_read():
    """Rule 5: both checks happen before anything is read from source"""
    read = []

    async def source():
        for item in ("x", "y"):
            read.append(item)
            yield item

    with pytest.raises(ValueError):
        asyncio.run(run_pipeline(source(), [to_text], 0))
    assert read == []
    with pytest.raises(TypeError):
        asyncio.run(run_pipeline(source(), ["to_text"], 4))
    assert read == []


def test_rule06_empty_stages_return_the_items_of_the_source():
    """Rule 6: When stages is empty, the function returns every item of source as a list in order"""
    assert asyncio.run(run_pipeline(agen([3, 1, 2]), [], 5)) == [3, 1, 2]
    assert asyncio.run(run_pipeline(agen(["k", ("v", 1), 0.5, "k"]), [], 2)) == ["k", ("v", 1), 0.5, "k"]


def test_rule08_fast_stage_is_held_back_by_the_bounded_queues():
    """Rule 8: because every queue is bounded, a fast stage can never be more than buffer items ahead of the next stage plus the one result it is waiting to put"""
    for buffer in (1, 4):
        count = {"fast_done": 0, "slow_started": 0}
        ahead = []

        async def fast(x):
            count["fast_done"] += 1
            return x

        async def slow(x):
            count["slow_started"] += 1
            for _ in range(6):
                await asyncio.sleep(0)
            ahead.append(count["fast_done"] - count["slow_started"])
            return x

        items = list(range(30))
        assert asyncio.run(run_pipeline(agen(items), [fast, slow], buffer)) == items
        assert max(ahead) <= buffer + 1


def test_rule10_none_is_an_item_and_a_stage_result():
    """Rule 10: End of input is signaled with a private sentinel object that is not None, so None is a valid item and a valid stage result"""
    async def same(x):
        return x

    async def none_for_odd(x):
        return None if x % 2 else x

    assert asyncio.run(run_pipeline(agen([None, None, None]), [same, same], 8)) == [None, None, None]
    assert asyncio.run(run_pipeline(agen([1, 2, 3, 4]), [none_for_odd], 8)) == [None, 2, None, 4]
    assert asyncio.run(run_pipeline(agen([5, 7]), [same, none_for_odd, same], 8)) == [None, None]


def test_rule11_exception_of_the_source_is_raised():
    """Rule 11: When source [...] raises an exception [...] the same exception is raised from run_pipeline"""
    async def source(error, before):
        for item in range(before):
            yield item
        raise error

    for before in (0, 4):
        error = ConnectionError("link lost")
        with pytest.raises(ConnectionError) as caught:
            asyncio.run(run_pipeline(source(error, before), [triple, to_text], 2))
        assert caught.value is error
