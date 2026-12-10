import threading

from src.solution import produce_consume


def test_rule02_three_workers_run_process_fn_in_three_threads():
    """Rule 2: using n_workers threads"""
    barrier = threading.Barrier(3)
    lock = threading.Lock()
    seen = []

    def fn(item):
        with lock:
            seen.append(threading.current_thread())
        try:
            # each call waits until three calls are in progress; the timeout only ends the test
            barrier.wait(timeout=10)
        except threading.BrokenBarrierError:
            pass
        return item

    produce_consume(["a", "b", "c", "d", "e", "f"], fn, 3)
    assert len(set(seen)) == 3


def test_rule03_first_item_finishes_last_and_stays_first():
    """Rule 3: returns results in input order"""
    last_done = threading.Event()

    def fn(item):
        if item == "w":
            # the first item finishes after the last one; the timeout only ends the test
            last_done.wait(timeout=10)
        if item == "z":
            last_done.set()
        return item.upper()

    assert produce_consume(["w", "x", "y", "z"], fn, 2) == ["W", "X", "Y", "Z"]


def test_rule05_worked_example():
    """Rule 5: Example: produce_consume([1,2,3], lambda x: x*2, 2) -> [2,4,6]"""
    assert produce_consume([1, 2, 3], lambda x: x * 2, 2) == [2, 4, 6]
