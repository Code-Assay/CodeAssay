import threading

import pytest

from src.solution import LockGraph


def test_rule03_acquire_returns_none():
    """Rule 3: acquire(name) -> None"""
    g = LockGraph()
    assert g.acquire("north") is None
    assert g.acquire("south") is None


def test_rule05_holdings_belong_to_the_calling_thread():
    """Rule 5: the calling thread (threading.get_ident())"""
    g = LockGraph()
    g.acquire("pump")
    seen = {}

    def other():
        seen["before"] = list(g.held())
        g.acquire("valve")
        seen["after"] = list(g.held())

    t = threading.Thread(target=other, daemon=True)
    t.start()
    t.join(10)
    assert seen.get("before") == []
    assert seen.get("after") == ["valve"]
    assert list(g.held()) == ["pump"]
    assert list(g.edges()) == []


def test_rule08_no_self_edge_after_second_acquire_of_a_held_lock():
    """Rule 8: (self edges are never added)"""
    g = LockGraph()
    g.acquire("disk")
    g.acquire("net")
    for name in ("disk", "net"):
        try:
            g.acquire(name)
        except RuntimeError:
            pass
    assert all(a != b for a, b in g.edges())


def test_rule09_second_acquire_by_the_same_thread_raises_runtime_error():
    """Rule 9: acquiring a lock the same thread already holds raises RuntimeError"""
    g = LockGraph()
    g.acquire("m1")
    g.acquire("m2")
    with pytest.raises(RuntimeError):
        g.acquire("m1")
    with pytest.raises(RuntimeError):
        g.acquire("m2")


def test_rule10_release_returns_none():
    """Rule 10: release(name) -> None"""
    g = LockGraph()
    g.acquire("left")
    g.acquire("right")
    assert g.release("left") is None
    assert g.release("right") is None


def test_rule12_release_of_a_lock_not_held_raises_runtime_error():
    """Rule 12: and raises RuntimeError when the thread does not hold it"""
    g = LockGraph()
    with pytest.raises(RuntimeError):
        g.release("cache")
    g.acquire("cache")
    g.acquire("index")
    g.release("cache")
    with pytest.raises(RuntimeError):
        g.release("cache")


def test_rule15_would_deadlock_follows_a_path_of_several_edges():
    """Rule 15: reports whether acquiring name now by the calling thread would close a cycle, that is whether the graph already contains a path from name to any lock the calling thread currently holds"""
    g = LockGraph()
    g.acquire("p")
    g.acquire("q")
    g.release("p")
    g.acquire("r")
    g.release("q")
    g.acquire("s")
    g.release("r")
    # edges p -> q, q -> r, r -> s; the thread holds "s" only
    assert g.would_deadlock("q")
    assert g.would_deadlock("p")
    g.release("s")
    g.acquire("p")
    # no path leads from "s" or from "r" back to "p"
    assert not g.would_deadlock("s")
    assert not g.would_deadlock("r")


def test_rule16_would_deadlock_is_false_for_a_known_name_when_nothing_is_held():
    """Rule 16: it returns False when the thread holds nothing"""
    g = LockGraph()
    g.acquire("x")
    g.acquire("y")
    g.release("y")
    g.release("x")
    assert g.would_deadlock("x") is False
    assert g.would_deadlock("y") is False
    g.acquire("y")
    g.acquire("x")
    g.release("x")
    g.release("y")
    # the graph now has the cycle x -> y -> x, and the thread still holds nothing
    assert g.would_deadlock("x") is False
    assert g.would_deadlock("y") is False


def test_rule25_held_returns_a_list_of_str():
    """Rule 25: held() -> list[str]"""
    g = LockGraph()
    assert isinstance(g.held(), list)
    g.acquire("only")
    names = g.held()
    assert isinstance(names, list)
    assert all(isinstance(n, str) for n in names)


def test_rule26_held_names_are_sorted():
    """Rule 26: returns the sorted names held by the calling thread"""
    g = LockGraph()
    for name in ("pear", "apple", "fig"):
        g.acquire(name)
    assert list(g.held()) == ["apple", "fig", "pear"]
    g.release("fig")
    g.acquire("banana")
    assert list(g.held()) == ["apple", "banana", "pear"]


def test_rule27_edges_read_while_other_threads_acquire_new_locks():
    """Rule 27: All methods are safe to call from several threads at once"""
    n_old, n_threads, n_names, every = 1000, 4, 2000, 50
    g = LockGraph()
    g.acquire("root")
    for i in range(n_old):
        g.acquire(f"old{i:05d}")
        g.release(f"old{i:05d}")
    g.release("root")
    expected = [("root", f"old{i:05d}") for i in range(n_old)]
    expected += [(f"base{k}", f"new{k}_{i:05d}") for k in range(n_threads) for i in range(n_names)]
    errors = []
    start = threading.Barrier(n_threads, timeout=30)

    def worker(k):
        try:
            start.wait()
            g.acquire(f"base{k}")
            for i in range(n_names):
                g.acquire(f"new{k}_{i:05d}")
                g.release(f"new{k}_{i:05d}")
                if i % every == 0 and len(g.edges()) > len(expected):
                    raise AssertionError("more edges than the calls can have added")
            g.release(f"base{k}")
        except BaseException as exc:  # noqa: BLE001
            errors.append(exc)

    threads = [threading.Thread(target=worker, args=(k,), daemon=True) for k in range(n_threads)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(10)
    assert errors == []
    assert [tuple(e) for e in g.edges()] == sorted(expected)
