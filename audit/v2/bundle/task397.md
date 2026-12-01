# task397: Deadlock Detector for Lock Ordering

## Description

Implement class LockGraph that records, per thread, the order in which named locks are taken and derives a lock-order graph. Lock names are non-empty str (ValueError otherwise). acquire(name) -> None records that the calling thread (threading.get_ident()) now holds name: for every lock the thread already holds, an edge held -> name is added to the graph (self edges are never added); acquiring a lock the same thread already holds raises RuntimeError. release(name) -> None removes name from the calling thread's held set and raises RuntimeError when the thread does not hold it. Edges are never removed. would_deadlock(name) -> bool reports whether acquiring name now by the calling thread would close a cycle, that is whether the graph already contains a path from name to any lock the calling thread currently holds; it returns False when the thread holds nothing or when name is unknown. cycles() -> list[list[str]] returns every elementary cycle of the graph as a list of names rotated to start at its smallest name, with the list of cycles sorted; the same cycle is reported once. edges() -> list[tuple[str, str]] returns the sorted edges. held() -> list[str] returns the sorted names held by the calling thread. All methods are safe to call from several threads at once (use a threading.Lock). Example: thread one acquires 'A' then 'B' and releases both, thread two acquires 'B'; then in thread two would_deadlock('A') is True, cycles() == [['A', 'B']], and edges() == [('A', 'B'), ('B', 'A')] after thread two acquires 'A'; in a program where every thread takes 'A' before 'B', cycles() == [].

## Reference solution (src/solution.py)

```python
import threading


class LockGraph:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._held = {}   # thread id -> list of names in acquisition order
        self._edges = {}  # name -> set of names

    @staticmethod
    def _check(name) -> None:
        if not isinstance(name, str) or not name:
            raise ValueError("lock name must be a non-empty str")

    def acquire(self, name: str) -> None:
        self._check(name)
        tid = threading.get_ident()
        with self._lock:
            held = self._held.setdefault(tid, [])
            if name in held:
                raise RuntimeError(f"{name!r} is already held by this thread")
            for other in held:
                self._edges.setdefault(other, set()).add(name)
            self._edges.setdefault(name, set())
            held.append(name)

    def release(self, name: str) -> None:
        self._check(name)
        tid = threading.get_ident()
        with self._lock:
            held = self._held.get(tid, [])
            if name not in held:
                raise RuntimeError(f"{name!r} is not held by this thread")
            held.remove(name)

    def _reachable(self, start: str) -> set:
        seen = set()
        stack = [start]
        while stack:
            node = stack.pop()
            for nxt in self._edges.get(node, ()):
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        return seen

    def would_deadlock(self, name: str) -> bool:
        self._check(name)
        tid = threading.get_ident()
        with self._lock:
            held = self._held.get(tid, [])
            if not held or name not in self._edges:
                return False
            return bool(self._reachable(name) & set(held))

    def cycles(self) -> list:
        with self._lock:
            found = set()

            def walk(start, node, path, seen):
                for nxt in sorted(self._edges.get(node, ())):
                    if nxt == start:
                        smallest = path.index(min(path))
                        found.add(tuple(path[smallest:] + path[:smallest]))
                    elif nxt not in seen and nxt > start:
                        walk(start, nxt, path + [nxt], seen | {nxt})

            for name in sorted(self._edges):
                walk(name, name, [name], {name})
            return sorted(list(c) for c in found)

    def edges(self) -> list:
        with self._lock:
            return sorted((a, b) for a, targets in self._edges.items() for b in targets)

    def held(self) -> list:
        with self._lock:
            return sorted(self._held.get(threading.get_ident(), []))
```

## Full test suite (tests/test_solution.py)

```python
import threading

import pytest

from src.solution import LockGraph


def in_thread(fn):
    result = {}

    def runner():
        try:
            result["value"] = fn()
        except BaseException as exc:  # noqa: BLE001
            result["error"] = exc

    t = threading.Thread(target=runner)
    t.start()
    t.join(2)
    assert not t.is_alive()
    if "error" in result:
        raise result["error"]
    return result.get("value")


def test_worked_example():
    g = LockGraph()

    def one():
        g.acquire("A")
        g.acquire("B")
        g.release("B")
        g.release("A")

    in_thread(one)

    def two():
        g.acquire("B")
        deadlock = g.would_deadlock("A")
        g.acquire("A")
        return deadlock

    assert in_thread(two) is True
    assert g.cycles() == [["A", "B"]]
    assert g.edges() == [("A", "B"), ("B", "A")]


def test_consistent_ordering_has_no_cycles():
    g = LockGraph()

    def worker():
        g.acquire("A")
        g.acquire("B")
        g.release("B")
        g.release("A")

    threads = [threading.Thread(target=worker) for _ in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(2)
    assert g.cycles() == []
    assert g.edges() == [("A", "B")]


def test_invalid_names():
    g = LockGraph()
    for bad in ("", None, 3):
        with pytest.raises(ValueError):
            g.acquire(bad)
        with pytest.raises(ValueError):
            g.release(bad)
        with pytest.raises(ValueError):
            g.would_deadlock(bad)


def test_double_acquire_and_bad_release_raise():
    g = LockGraph()
    g.acquire("A")
    with pytest.raises(RuntimeError):
        g.acquire("A")
    with pytest.raises(RuntimeError):
        g.release("B")
    g.release("A")
    with pytest.raises(RuntimeError):
        g.release("A")
    assert g.held() == []


def test_would_deadlock_false_without_holdings_or_unknown_lock():
    g = LockGraph()
    assert g.would_deadlock("A") is False
    g.acquire("A")
    assert g.would_deadlock("Z") is False
    assert g.would_deadlock("A") is False
    g.release("A")


def test_held_is_per_thread_and_sorted():
    g = LockGraph()
    g.acquire("B")
    g.acquire("A")
    assert g.held() == ["A", "B"]
    assert in_thread(lambda: g.held()) == []
    g.release("A")
    assert g.held() == ["B"]
    g.release("B")


def test_edges_added_for_every_held_lock_and_never_removed():
    g = LockGraph()
    g.acquire("A")
    g.acquire("B")
    g.acquire("C")
    assert g.edges() == [("A", "B"), ("A", "C"), ("B", "C")]
    for name in ("C", "B", "A"):
        g.release(name)
    assert g.edges() == [("A", "B"), ("A", "C"), ("B", "C")]


def test_three_lock_cycle_detected_through_a_path():
    g = LockGraph()
    in_thread(lambda: (g.acquire("A"), g.acquire("B"), g.release("B"), g.release("A")))
    in_thread(lambda: (g.acquire("B"), g.acquire("C"), g.release("C"), g.release("B")))
    g.acquire("C")
    assert g.would_deadlock("A") is True
    assert g.would_deadlock("B") is True
    assert g.would_deadlock("D") is False
    g.acquire("A")
    assert g.cycles() == [["A", "B", "C"]]
    g.release("A")
    g.release("C")


def test_multiple_cycles_reported_once_each_and_sorted():
    g = LockGraph()
    in_thread(lambda: (g.acquire("A"), g.acquire("B"), g.release("B"), g.release("A")))
    in_thread(lambda: (g.acquire("B"), g.acquire("A"), g.release("A"), g.release("B")))
    in_thread(lambda: (g.acquire("C"), g.acquire("D"), g.release("D"), g.release("C")))
    in_thread(lambda: (g.acquire("D"), g.acquire("C"), g.release("C"), g.release("D")))
    in_thread(lambda: (g.acquire("B"), g.acquire("A"), g.release("A"), g.release("B")))
    assert g.cycles() == [["A", "B"], ["C", "D"]]


def test_no_self_edges():
    g = LockGraph()
    g.acquire("A")
    g.release("A")
    g.acquire("A")
    assert g.edges() == []
    assert g.cycles() == []
    g.release("A")


def test_concurrent_recording_is_consistent():
    g = LockGraph()
    barrier = threading.Barrier(8, timeout=2)

    def worker(i):
        first, second = ("A", "B") if i % 2 == 0 else ("B", "A")
        barrier.wait()
        g.acquire(first)
        g.acquire(second)
        g.release(second)
        g.release(first)

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(2)
    assert g.edges() == [("A", "B"), ("B", "A")]
    assert g.cycles() == [["A", "B"]]


def test_would_deadlock_uses_current_holdings_only():
    g = LockGraph()
    in_thread(lambda: (g.acquire("A"), g.acquire("B"), g.release("B"), g.release("A")))
    g.acquire("B")
    assert g.would_deadlock("A") is True
    g.release("B")
    assert g.would_deadlock("A") is False


def test_cycle_search_does_not_revisit_nodes_larger_than_the_start():
    g = LockGraph()
    in_thread(lambda: (g.acquire("A"), g.acquire("B"), g.release("B"), g.release("A")))
    in_thread(lambda: (g.acquire("B"), g.acquire("C"), g.release("C"), g.release("B")))
    in_thread(lambda: (g.acquire("C"), g.acquire("B"), g.release("B"), g.release("C")))
    assert g.cycles() == [["B", "C"]]
    assert g.edges() == [("A", "B"), ("B", "C"), ("C", "B")]
```
