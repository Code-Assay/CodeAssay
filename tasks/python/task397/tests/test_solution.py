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
