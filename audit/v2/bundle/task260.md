# task260: Single-Flight Call Deduplicator

## Description

In src/solution.py implement class SingleFlight using only the Python standard library. SingleFlight() takes no arguments. do(key: str, fn: Callable[[], Any]) -> Any runs fn() and returns its result, with one rule: while a call for key is in progress, every other thread that calls do with the same key does not run its own fn; it blocks until the in-progress call finishes and then receives the same result object, or, when the in-progress fn raised, the same exception instance is raised in every waiting caller and in the caller that ran fn. When the call finishes the key is forgotten, so a later do(key, fn) runs fn again. Calls with different keys never wait for each other. The property in_flight returns a new set of the keys whose call is currently running. The property stats returns a new dict {'calls': int, 'shared': int} where calls counts how many times do actually ran a fn and shared counts callers that waited for and reused another caller's result; both start at 0. forget(key: str) -> None removes key from the in-flight table without interrupting the running call, so a subsequent do(key, fn) runs fn afresh while the earlier callers still receive the earlier result; forgetting an unknown key does nothing. All methods are safe to call from several threads: one lock guards the table and the counters, the lookup and the registration of a new call happen under that lock, and fn runs outside the lock. Tests cannot see the lock; they observe that ten threads released together on one key make fn run exactly once and all receive the identical result, and that stats then reports calls 1 and shared 9. Example: sf = SingleFlight(); sf.do('k', lambda: 41 + 1) returns 42; sf.in_flight is set(); sf.do('k', lambda: 'again') returns 'again' because the first call had finished; sf.stats is {'calls': 2, 'shared': 0}.

## Reference solution (src/solution.py)

```python
"""Single-flight deduplication of concurrent calls that share a key."""

import threading


class _Call:
    def __init__(self):
        self.done = threading.Event()
        self.result = None
        self.error = None


class SingleFlight:
    def __init__(self):
        self._lock = threading.Lock()
        self._calls = {}
        self._n_calls = 0
        self._n_shared = 0

    def do(self, key, fn):
        with self._lock:
            call = self._calls.get(key)
            leader = call is None
            if leader:
                call = _Call()
                self._calls[key] = call
                self._n_calls += 1
            else:
                self._n_shared += 1
        if leader:
            try:
                call.result = fn()
            except BaseException as exc:
                call.error = exc
            finally:
                with self._lock:
                    if self._calls.get(key) is call:
                        del self._calls[key]
                call.done.set()
        else:
            call.done.wait()
        if call.error is not None:
            raise call.error
        return call.result

    @property
    def in_flight(self):
        with self._lock:
            return set(self._calls)

    @property
    def stats(self):
        with self._lock:
            return {"calls": self._n_calls, "shared": self._n_shared}

    def forget(self, key):
        with self._lock:
            self._calls.pop(key, None)
```

## Full test suite (tests/test_solution.py)

```python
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


def test_ten_threads_on_one_key_run_fn_once_and_share_the_result():
    for _ in range(10):
        sf = SingleFlight()
        runs = []
        barrier = threading.Barrier(10)
        go = threading.Event()
        results = [None] * 10

        def fn():
            runs.append(1)
            assert go.wait(timeout=5)
            return object()

        def worker(i):
            barrier.wait()
            results[i] = sf.do("key", fn)

        def release(_):
            wait_until(lambda: sum(sf.stats.values()) == 10)
            go.set()

        threading.Thread(target=release, args=(0,)).start()
        run_threads(10, worker)
        assert len(runs) == 1
        assert all(r is results[0] for r in results)
        assert sf.stats == {"calls": 1, "shared": 9}
        assert sf.in_flight == set()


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


def test_forget_lets_a_new_call_start_while_the_old_one_runs():
    sf = SingleFlight()
    started = threading.Event()
    go = threading.Event()

    def slow():
        started.set()
        assert go.wait(timeout=5)
        return "old"

    out = []
    t = threading.Thread(target=lambda: out.append(sf.do("k", slow)))
    t.start()
    assert started.wait(timeout=5)
    assert sf.in_flight == {"k"}
    sf.forget("k")
    assert sf.in_flight == set()
    assert sf.do("k", lambda: "new") == "new"
    go.set()
    t.join(timeout=5)
    assert out == ["old"]
    assert sf.stats == {"calls": 2, "shared": 0}
    assert sf.in_flight == set()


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


def test_sequential_exception_is_reraised_and_key_is_forgotten():
    sf = SingleFlight()

    def fail():
        raise ValueError("bad")

    with pytest.raises(ValueError):
        sf.do("k", fail)
    assert sf.in_flight == set()
    assert sf.do("k", lambda: 3) == 3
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


def test_forget_unknown_key_is_a_no_op():
    sf = SingleFlight()
    sf.forget("missing")
    assert sf.in_flight == set()
    assert sf.do("missing", lambda: 1) == 1
    sf.forget("missing")
    assert sf.do("missing", lambda: 2) == 2
    assert sf.stats == {"calls": 2, "shared": 0}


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


def test_waiters_receive_the_identical_result_object():
    sf = SingleFlight()
    started = threading.Event()
    go = threading.Event()
    payload = [1, 2, 3]

    def slow():
        started.set()
        assert go.wait(timeout=5)
        return payload

    out = []
    threads = [threading.Thread(target=lambda: out.append(sf.do("k", slow)))]
    threads[0].start()
    assert started.wait(timeout=5)
    threads += [threading.Thread(target=lambda: out.append(sf.do("k", list))) for _ in range(3)]
    for t in threads[1:]:
        t.start()
    wait_until(lambda: sf.stats["shared"] == 3)
    go.set()
    for t in threads:
        t.join(timeout=5)
    assert len(out) == 4
    assert all(o is payload for o in out)
```
