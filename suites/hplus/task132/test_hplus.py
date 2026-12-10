import threading

import pytest

from src.solution import run_bounded


def test_rule04_results_keep_the_order_of_fns_when_later_callables_finish_first():
    """Rule 4: in the order of `fns`"""
    b_done = threading.Event()
    c_done = threading.Event()

    # With three callables running at once they finish in the order c, b, a.
    # The timeouts only end the test if a program runs fewer of them at once.
    def a():
        b_done.wait(timeout=5)
        return "a"

    def b():
        c_done.wait(timeout=5)
        b_done.set()
        return "b"

    def c():
        c_done.set()
        return "c"

    assert run_bounded([a, b, c], 3) == ["a", "b", "c"]


def test_rule05_max_concurrent_below_one_raises_value_error():
    """Rule 5: max_concurrent>=1 else ValueError"""
    with pytest.raises(ValueError):
        run_bounded([lambda: 7, lambda: 8], 0)
    with pytest.raises(ValueError):
        run_bounded([lambda: 7], -3)


def test_rule07_worked_example():
    """Rule 7: Example: run_bounded([lambda: 1, lambda: 2], 2) -> [1, 2]"""
    assert run_bounded([lambda: 1, lambda: 2], 2) == [1, 2]
