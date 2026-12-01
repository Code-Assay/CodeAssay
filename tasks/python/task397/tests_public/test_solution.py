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


def test_held_is_per_thread_and_sorted():
    g = LockGraph()
    g.acquire("B")
    g.acquire("A")
    assert g.held() == ["A", "B"]
    assert in_thread(lambda: g.held()) == []
    g.release("A")
    assert g.held() == ["B"]
    g.release("B")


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


def test_no_self_edges():
    g = LockGraph()
    g.acquire("A")
    g.release("A")
    g.acquire("A")
    assert g.edges() == []
    assert g.cycles() == []
    g.release("A")


def test_would_deadlock_uses_current_holdings_only():
    g = LockGraph()
    in_thread(lambda: (g.acquire("A"), g.acquire("B"), g.release("B"), g.release("A")))
    g.acquire("B")
    assert g.would_deadlock("A") is True
    g.release("B")
    assert g.would_deadlock("A") is False
