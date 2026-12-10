import threading

import pytest

from src.solution import BoundedBlockingQueue


def test_rule05_put_with_timeout_none_waits_until_a_slot_is_free():
    """Rule 5: timeout=None waits forever"""
    q = BoundedBlockingQueue(2)
    assert q.put(10) is True
    assert q.put(20) is True
    results = []
    started = threading.Event()

    def producer():
        started.set()
        results.append(q.put(30, timeout=None))

    t = threading.Thread(target=producer, daemon=True)
    t.start()
    assert started.wait(timeout=10)
    # A put that does not wait returns in this window. A put that waits is still blocked after it.
    t.join(timeout=0.3)
    assert results == []
    assert q.get() == 10
    t.join(timeout=10)
    assert results == [True]
    assert q.size() == 2


def test_rule06_put_with_timeout_zero_on_a_full_queue_returns_at_once():
    """Rule 6: timeout=0 tries once without blocking"""
    q = BoundedBlockingQueue(2)
    assert q.put("a") is True
    assert q.put("b") is True
    results = []

    def producer():
        results.append(q.put("c", timeout=0))

    # The call runs in a second thread so that a put that blocks fails the test and does not stop the run.
    t = threading.Thread(target=producer, daemon=True)
    t.start()
    t.join(timeout=10)
    assert results == [False]
    assert q.size() == 2


def test_rule07_get_returns_and_removes_the_oldest_item():
    """Rule 7: get(timeout: float | None = None) returns and removes the oldest item"""
    q = BoundedBlockingQueue(3)
    for item in ("x", "y", "z"):
        q.put(item)
    assert q.get() == "x"
    assert q.size() == 2
    q.put("w")
    assert [q.get(), q.get(), q.get()] == ["y", "z", "w"]
    assert q.size() == 0


def test_rule09_get_on_an_empty_queue_raises_timeout_error():
    """Rule 9: and raises TimeoutError if timeout seconds elapse first"""
    q = BoundedBlockingQueue(3)
    with pytest.raises(TimeoutError):
        q.get(timeout=0.05)
    q.put("only")
    assert q.get() == "only"
    with pytest.raises(TimeoutError):
        q.get(timeout=0.02)


def test_rule12_worked_example():
    """Rule 12: Example: q = BoundedBlockingQueue(1); q.put('a') returns True and size() is 1; a second thread calling q.put('b') blocks; once the first thread calls q.get() and receives 'a', the blocked put completes and returns True; q.get(timeout=0.1) on an empty queue raises TimeoutError."""
    q = BoundedBlockingQueue(1)
    assert q.put("a") is True
    assert q.size() == 1
    results = []
    started = threading.Event()

    def second():
        started.set()
        results.append(q.put("b"))

    t = threading.Thread(target=second, daemon=True)
    t.start()
    assert started.wait(timeout=10)
    # A put that does not block returns in this window. A put that blocks is still blocked after it.
    t.join(timeout=0.3)
    assert results == []
    assert q.get() == "a"
    t.join(timeout=10)
    assert results == [True]
    q.get()
    with pytest.raises(TimeoutError):
        q.get(timeout=0.1)
