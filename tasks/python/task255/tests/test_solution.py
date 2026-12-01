import asyncio

import pytest

from src.solution import gather_limited


class Counter:
    def __init__(self):
        self.active = 0
        self.peak = 0
        self.started = []
        self.finished = []
        self.cancelled = []

    def work(self, name, delay=0.0, result=None, error=None):
        async def coro():
            self.active += 1
            self.peak = max(self.peak, self.active)
            self.started.append(name)
            try:
                for _ in range(3):
                    await asyncio.sleep(delay)
                if error is not None:
                    raise error
                return name if result is None else result
            except asyncio.CancelledError:
                self.cancelled.append(name)
                raise
            finally:
                self.active -= 1
                self.finished.append(name)

        return coro()


async def double(x):
    await asyncio.sleep(0)
    return 2 * x


async def boom():
    raise ValueError("bad")


def test_example_from_description():
    assert asyncio.run(gather_limited([double(1), double(2), double(3)], 2)) == [2, 4, 6]
    out = asyncio.run(
        gather_limited([double(1), boom(), double(3)], 2, cancel_on_error=False)
    )
    assert len(out) == 3
    assert out[0] == 2 and out[2] == 6
    assert isinstance(out[1], ValueError)
    with pytest.raises(ValueError):
        asyncio.run(gather_limited([double(1), boom(), double(3)], 2, cancel_on_error=True))


def test_results_keep_input_order_when_completion_order_differs():
    c = Counter()
    coros = [c.work("a", 0.006), c.work("b", 0.001), c.work("c", 0.003), c.work("d", 0.0)]
    out = asyncio.run(gather_limited(coros, 4))
    assert out == ["a", "b", "c", "d"]
    assert c.finished == ["d", "b", "c", "a"]


def test_peak_concurrency_equals_limit():
    c = Counter()
    coros = [c.work(i, 0.001) for i in range(10)]
    out = asyncio.run(gather_limited(coros, 3))
    assert out == list(range(10))
    assert c.peak == 3
    assert c.started == list(range(10))


def test_limit_below_one_raises_before_starting():
    c = Counter()
    coros = [c.work(0), c.work(1)]
    with pytest.raises(ValueError):
        asyncio.run(gather_limited(coros, 0))
    with pytest.raises(ValueError):
        asyncio.run(gather_limited(coros, -2))
    assert c.started == []
    for coro in coros:
        coro.close()


def test_cancel_on_error_cancels_running_and_skips_unstarted():
    c = Counter()
    coros = [
        c.work("slow", 0.01),
        c.work("fail", 0.001, error=KeyError("k")),
        c.work("later", 0.0),
        c.work("never", 0.0),
    ]
    with pytest.raises(KeyError):
        asyncio.run(gather_limited(coros, 2))
    assert c.started == ["slow", "fail"]
    assert c.cancelled == ["slow"]
    assert "never" not in c.started and "later" not in c.started
    assert c.active == 0


def test_no_cancel_returns_exception_instances_in_place():
    c = Counter()
    coros = [
        c.work("a", 0.0),
        c.work("b", 0.0, error=KeyError("b")),
        c.work("c", 0.0),
        c.work("d", 0.0, error=RuntimeError("d")),
    ]
    out = asyncio.run(gather_limited(coros, 2, cancel_on_error=False))
    assert out[0] == "a" and out[2] == "c"
    assert isinstance(out[1], KeyError)
    assert isinstance(out[3], RuntimeError)
    assert sorted(c.started) == ["a", "b", "c", "d"]
    assert c.cancelled == []


def test_empty_list_returns_empty_list():
    assert asyncio.run(gather_limited([], 1)) == []
    assert asyncio.run(gather_limited([], 5, cancel_on_error=False)) == []


def test_first_exception_by_completion_time_is_raised():
    c = Counter()
    coros = [
        c.work("late", 0.01, error=KeyError("late")),
        c.work("early", 0.0, error=IndexError("early")),
    ]
    with pytest.raises(IndexError):
        asyncio.run(gather_limited(coros, 2))
    assert c.finished[0] == "early"
    assert c.cancelled == ["late"]


def test_limit_above_count_runs_all_at_once():
    c = Counter()
    coros = [c.work(i, 0.001) for i in range(4)]
    assert asyncio.run(gather_limited(coros, 50)) == [0, 1, 2, 3]
    assert c.peak == 4


def test_limit_one_runs_sequentially_in_input_order():
    c = Counter()
    coros = [c.work(i, 0.0) for i in range(5)]
    assert asyncio.run(gather_limited(coros, 1)) == [0, 1, 2, 3, 4]
    assert c.peak == 1
    assert c.started == [0, 1, 2, 3, 4]
    assert c.finished == [0, 1, 2, 3, 4]


def test_awaitables_that_never_suspend_run_one_after_another():
    c = Counter()

    def instant(i):
        async def coro():
            c.active += 1
            c.peak = max(c.peak, c.active)
            c.started.append(i)
            c.active -= 1
            return i

        return coro()

    assert asyncio.run(gather_limited([instant(i) for i in range(5)], 3)) == [0, 1, 2, 3, 4]
    assert c.peak == 1
    assert c.started == [0, 1, 2, 3, 4]


def test_already_created_tasks_are_accepted_and_kept_in_order():
    async def main():
        tasks = [asyncio.ensure_future(double(i)) for i in (1, 2, 3)]
        return await gather_limited(tasks, 1)

    assert asyncio.run(main()) == [2, 4, 6]
