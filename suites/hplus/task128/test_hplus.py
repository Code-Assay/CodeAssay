import threading

from src.solution import parallel_map


def test_rule02_never_more_than_workers_calls_at_once():
    """Rule 2: using up to `workers` threads"""
    for workers, count in ((2, 4), (3, 6)):
        lock = threading.Lock()
        state = {"current": 0, "peak": 0}
        too_many = threading.Event()

        def fn(x):
            with lock:
                state["current"] += 1
                state["peak"] = max(state["peak"], state["current"])
                if state["current"] > workers:
                    too_many.set()
            # Hold the call for a short time so that calls can overlap. The wait only
            # gives a program with too many threads the time to show it.
            too_many.wait(0.1)
            with lock:
                state["current"] -= 1
            return x

        parallel_map(fn, list(range(count)), workers=workers)
        assert state["peak"] <= workers


def test_rule03_later_item_finishes_first():
    """Rule 3: returns results in INPUT order"""
    release = threading.Event()

    def fn(word):
        if word == "first":
            # Held until the call for the last item has started. The limit only ends
            # the test for a program that runs the items one after the other.
            release.wait(5)
        elif word == "last":
            release.set()
        return word.upper()

    result = parallel_map(fn, ["first", "middle", "last"], workers=2)
    assert result == ["FIRST", "MIDDLE", "LAST"]


def test_rule05_empty_items_give_empty_list():
    """Rule 5: empty items -> []"""
    assert parallel_map(str, []) == []
    assert parallel_map(lambda x: x + 1, [], workers=2) == []


def test_rule06_worked_example():
    """Rule 6: Example: parallel_map(lambda x: x*x, [1,2,3]) -> [1, 4, 9]"""
    assert parallel_map(lambda x: x*x, [1,2,3]) == [1, 4, 9]
