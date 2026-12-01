import threading

import pytest

from src.solution import NonceRegistry


def test_worked_example():
    r = NonceRegistry(30)
    assert r.check_and_store("n1", 100, 100) is True
    assert r.check_and_store("n1", 100, 100) is False
    assert r.check_and_store("n2", 60, 100) is False
    assert r.purge(200) == 1
    assert r.check_and_store("n1", 200, 200) is True


def test_invalid_window_raises_value_error():
    for bad in (0, -1, True, 2.5):
        with pytest.raises(ValueError):
            NonceRegistry(bad)


def test_empty_or_non_str_nonce_returns_false_without_storing():
    r = NonceRegistry(30)
    assert r.check_and_store("", 1, 1) is False
    assert r.check_and_store(None, 1, 1) is False
    assert r.check_and_store(123, 1, 1) is False
    assert r.size == 0


def test_purge_keeps_nonces_inside_window_boundary():
    r = NonceRegistry(30)
    r.check_and_store("old", 70, 70)
    r.check_and_store("edge", 71, 71)
    assert r.purge(101) == 1
    assert r.seen("old") is False and r.seen("edge") is True


def test_concurrent_same_nonce_admits_exactly_one():
    r = NonceRegistry(60)
    barrier = threading.Barrier(8)
    results = []
    lock = threading.Lock()

    def worker():
        barrier.wait()
        ok = r.check_and_store("shared", 50, 50)
        with lock:
            results.append(ok)

    threads = [threading.Thread(target=worker) for _ in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert results.count(True) == 1 and len(results) == 8
    assert r.size == 1


def test_distinct_nonces_are_independent():
    r = NonceRegistry(30)
    assert all(r.check_and_store(f"n{i}", 10, 10) for i in range(5))
    assert r.size == 5
