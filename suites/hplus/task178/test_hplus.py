import threading
import time

from src.solution import PhaseBarrier


def _reached(predicate, seconds=10.0):
    """Look at predicate() until it holds or the time is over, and return its last value."""
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if predicate():
            return True
        threading.Event().wait(0.005)
    return bool(predicate())


def _join_all(threads, seconds=10.0):
    end = time.monotonic() + seconds
    for t in threads:
        t.join(timeout=max(0.0, end - time.monotonic()))


def test_rule05_wait_returns_each_index_of_the_phase_once():
    """Rule 5: wait returns the arrival index for that phase, an integer 0..parties-1"""
    parties = 5
    b = PhaseBarrier(parties)
    first_phase, second_phase = [], []
    lock = threading.Lock()

    def worker():
        try:
            one = b.wait(timeout=10)
            two = b.wait(timeout=10)
        except Exception:
            return
        with lock:
            first_phase.append(one)
            second_phase.append(two)

    threads = [threading.Thread(target=worker, daemon=True) for _ in range(parties)]
    for t in threads:
        t.start()
    _join_all(threads)
    assert sorted(first_phase) == [0, 1, 2, 3, 4]
    assert sorted(second_phase) == [0, 1, 2, 3, 4]
    assert all(isinstance(i, int) for i in first_phase + second_phase)


def test_rule06_first_arrival_gets_zero_and_tripping_call_gets_last_index():
    """Rule 6: where the first thread to arrive gets 0 and the thread that trips the barrier gets parties-1"""
    b = PhaseBarrier(3)
    got = {}

    def worker(name):
        try:
            got[name] = b.wait(timeout=10)
        except Exception:
            pass

    first = threading.Thread(target=worker, args=("first",), daemon=True)
    first.start()
    assert _reached(lambda: b.n_waiting() == 1)
    second = threading.Thread(target=worker, args=("second",), daemon=True)
    second.start()
    assert _reached(lambda: b.n_waiting() == 2)
    tripping = b.wait(timeout=10)
    _join_all([first, second])
    assert got.get("first") == 0
    assert tripping == 2


def test_rule09_wait_without_timeout_keeps_waiting():
    """Rule 9: (timeout=None waits forever)"""
    by_default = PhaseBarrier(2)
    by_keyword = PhaseBarrier(2)
    left_wait = threading.Event()
    about_to_wait = [threading.Event(), threading.Event()]

    def worker(call, flag):
        flag.set()
        try:
            call()
        except Exception:
            pass
        finally:
            left_wait.set()

    threads = [
        threading.Thread(target=worker, args=(lambda: by_default.wait(), about_to_wait[0]), daemon=True),
        threading.Thread(target=worker, args=(lambda: by_keyword.wait(timeout=None), about_to_wait[1]), daemon=True),
    ]
    for t in threads:
        t.start()
    for flag in about_to_wait:
        flag.wait(timeout=10)
    # the second party of either barrier never arrives, so after a fixed short time both calls still wait
    try:
        assert not left_wait.wait(timeout=0.5)
    finally:
        # let the two threads go
        for barrier in (by_default, by_keyword):
            try:
                barrier.wait(timeout=0.01)
            except Exception:
                pass


def test_rule10_n_waiting_returns_an_int():
    """Rule 10: n_waiting() -> int"""
    b = PhaseBarrier(2)
    assert isinstance(b.n_waiting(), int)


def test_rule11_n_waiting_counts_the_blocked_threads():
    """Rule 11: returns how many threads are currently blocked in the present phase"""
    b = PhaseBarrier(5)

    def worker():
        try:
            b.wait(timeout=10)
        except Exception:
            pass

    for expected in (1, 2, 3):
        threading.Thread(target=worker, daemon=True).start()
        assert _reached(lambda: b.n_waiting() == expected)


def test_rule12_parties_attribute_holds_the_configured_count():
    """Rule 12: the attribute parties holds the configured party count"""
    assert PhaseBarrier(3).parties == 3
    assert PhaseBarrier(7).parties == 7


def test_rule13_worked_example():
    """Rule 13: Example: b = PhaseBarrier(3); two threads call b.wait() and block while n_waiting() is 2; when a third thread calls b.wait() all three unblock, having returned the indices 0, 1 and 2 in some arrival order; the same barrier then works again for the next phase"""
    b = PhaseBarrier(3)
    got = []
    lock = threading.Lock()

    def worker():
        try:
            index = b.wait()
        except Exception:
            return
        with lock:
            got.append(index)

    two = [threading.Thread(target=worker, daemon=True) for _ in range(2)]
    for t in two:
        t.start()
    assert _reached(lambda: b.n_waiting() == 2)
    assert all(t.is_alive() for t in two)
    third = threading.Thread(target=worker, daemon=True)
    third.start()
    _join_all(two + [third])
    assert sorted(got) == [0, 1, 2]

    del got[:]
    again = [threading.Thread(target=worker, daemon=True) for _ in range(3)]
    for t in again:
        t.start()
    _join_all(again)
    assert sorted(got) == [0, 1, 2]
