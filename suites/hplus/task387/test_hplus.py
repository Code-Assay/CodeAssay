import pytest

from src.solution import Scheduler


def test_rule18_fn_that_is_not_callable_raises_type_error():
    """Rule 18: and both raise TypeError when fn is not callable"""
    scheduler = Scheduler(lambda: 7.0)
    for bad in (None, 3.5, ["job"], {"fn": print}):
        with pytest.raises(TypeError):
            scheduler.every(2, bad)
        with pytest.raises(TypeError):
            scheduler.once(0, bad)


def test_rule23_run_pending_reads_the_clock_once():
    """Rule 23: reads clock() once"""
    now = [0.0]
    reads = [0]

    def clock():
        reads[0] += 1
        return now[0]

    scheduler = Scheduler(clock)
    scheduler.every(2, lambda: None)
    scheduler.once(3, lambda: None)
    scheduler.every(50, lambda: None)
    now[0] = 4.0
    reads[0] = 0
    scheduler.run_pending()
    assert reads[0] == 1
    now[0] = 4.5
    reads[0] = 0
    scheduler.run_pending()
    assert reads[0] == 1
