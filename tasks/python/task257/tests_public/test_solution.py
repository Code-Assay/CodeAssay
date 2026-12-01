import threading
import time

import pytest

from src.solution import Pipeline, PipelineError, map_stage


def slow_by_reverse_index(delays):
    """Return a stage that sleeps delays[item] and records completion order."""
    order = []
    lock = threading.Lock()

    def stage(item):
        time.sleep(delays[item])
        with lock:
            order.append(item)
        return item * 10

    return stage, order


def bad(x):
    if x == 6:
        raise KeyError(x)
    return x


def test_output_order_is_input_order_despite_completion_order():
    gates = {i: threading.Event() for i in range(4)}
    order = []
    lock = threading.Lock()

    def stage(item):
        assert gates[item].wait(5)
        with lock:
            order.append(item)
        return item * 10

    result = {}

    def run():
        result["out"] = Pipeline([stage], workers=4).run([0, 1, 2, 3])

    runner = threading.Thread(target=run)
    runner.start()
    for item in (3, 2, 1, 0):
        gates[item].set()
        deadline = time.monotonic() + 5
        while len(order) < 4 - item:
            assert time.monotonic() < deadline
            time.sleep(0.001)
    runner.join(5)
    assert not runner.is_alive()
    assert result["out"] == [0, 10, 20, 30]
    assert order == [3, 2, 1, 0]


def test_invalid_workers_and_non_callable_stage_raise():
    with pytest.raises(ValueError):
        Pipeline([lambda x: x], workers=0)
    with pytest.raises(ValueError):
        map_stage(lambda x: x, [1], 0)
    with pytest.raises(TypeError):
        Pipeline([lambda x: x, "not callable"])
    with pytest.raises(TypeError):
        map_stage(42, [1], 1)
    assert Pipeline([lambda x: x], workers=1).run([1]) == [1]


def test_empty_items_returns_empty_list():
    calls = []
    assert Pipeline([calls.append], workers=2).run([]) == []
    assert map_stage(calls.append, [], 3) == []
    assert calls == []


def test_single_item_single_worker_and_stage_sequencing():
    seen = []
    stages = [lambda x: seen.append(("a", x)) or x + 1, lambda x: seen.append(("b", x)) or x * 3]
    assert Pipeline(stages, workers=1).run([4]) == [15]
    assert seen == [("a", 4), ("b", 5)]
    seen.clear()
    assert Pipeline(stages, workers=1).run([1, 2]) == [6, 9]
    assert seen == [("a", 1), ("a", 2), ("b", 2), ("b", 3)]


def test_default_workers_is_four():
    barrier = threading.Barrier(4)

    def stage(x):
        barrier.wait(timeout=0.5)
        return x * 2

    assert Pipeline([stage]).run([1, 2, 3, 4]) == [2, 4, 6, 8]
    barrier5 = threading.Barrier(5)

    def stage5(x):
        barrier5.wait(timeout=0.5)
        return x

    with pytest.raises(PipelineError):
        Pipeline([stage5]).run([1, 2, 3, 4, 5])
