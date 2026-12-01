import sys
import threading
import time

import pytest

from src.solution import SingleFlight


def run_threads(n, target):
    old = sys.getswitchinterval()
    sys.setswitchinterval(1e-6)
    try:
        threads = [threading.Thread(target=target, args=(i,)) for i in range(n)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)
        assert all(not t.is_alive() for t in threads)
    finally:
        sys.setswitchinterval(old)


def wait_until(predicate, timeout=2.0):
    deadline = time.monotonic() + timeout
    while not predicate():
        assert time.monotonic() < deadline, "condition not reached"
        time.sleep(0.001)


def test_example_from_description():
    sf = SingleFlight()
    assert sf.do("k", lambda: 41 + 1) == 42
    assert sf.in_flight == set()
    assert sf.do("k", lambda: "again") == "again"
    assert sf.stats == {"calls": 2, "shared": 0}


def test_exception_is_raised_in_every_waiting_caller():
    sf = SingleFlight()
    started = threading.Event()
    go = threading.Event()
    err = KeyError("boom")

    def leader_fn():
        started.set()
        assert go.wait(timeout=5)
        raise err

    caught = []

    def leader():
        try:
            sf.do("k", leader_fn)
        except KeyError as exc:
            caught.append(exc)

    def waiter():
        try:
            sf.do("k", lambda: "never")
        except KeyError as exc:
            caught.append(exc)

    threads = [threading.Thread(target=leader)]
    threads[0].start()
    assert started.wait(timeout=5)
    threads += [threading.Thread(target=waiter) for _ in range(4)]
    for t in threads[1:]:
        t.start()
    wait_until(lambda: sf.stats["shared"] == 4)
    go.set()
    for t in threads:
        t.join(timeout=5)
    assert len(caught) == 5
    assert all(exc is err for exc in caught)
    assert sf.in_flight == set()
    assert sf.stats == {"calls": 1, "shared": 4}


def test_different_keys_run_concurrently():
    sf = SingleFlight()
    inside = threading.Barrier(3)
    results = {}

    def make(key):
        def fn():
            inside.wait(timeout=5)
            return key.upper()

        return fn

    def worker(key):
        results[key] = sf.do(key, make(key))

    threads = [threading.Thread(target=worker, args=(k,)) for k in ("a", "b")]
    for t in threads:
        t.start()
    inside.wait(timeout=5)
    for t in threads:
        t.join(timeout=5)
    assert results == {"a": "A", "b": "B"}
    assert sf.stats == {"calls": 2, "shared": 0}


def test_initial_state_and_single_call_with_none_result():
    sf = SingleFlight()
    assert sf.in_flight == set()
    assert sf.stats == {"calls": 0, "shared": 0}
    assert sf.do("k", lambda: None) is None
    assert sf.stats == {"calls": 1, "shared": 0}
    snapshot = sf.stats
    snapshot["calls"] = 99
    assert sf.stats == {"calls": 1, "shared": 0}


def test_threads_on_four_keys_run_each_fn_once():
    sf = SingleFlight()
    runs = {k: [] for k in "abcd"}
    barrier = threading.Barrier(40)
    results = [None] * 40

    go = threading.Event()

    def make(key):
        def fn():
            runs[key].append(1)
            assert go.wait(5)
            return key * 2

        return fn

    def worker(i):
        key = "abcd"[i % 4]
        barrier.wait()
        results[i] = sf.do(key, make(key))

    def release_when_everyone_registered():
        wait_until(lambda: sum(sf.stats.values()) == 40)
        go.set()

    threading.Thread(target=release_when_everyone_registered).start()
    run_threads(40, worker)
    assert all(len(v) == 1 for v in runs.values())
    assert results == ["abcd"[i % 4] * 2 for i in range(40)]
    assert sf.stats == {"calls": 4, "shared": 36}
    assert sf.in_flight == set()
