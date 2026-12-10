import threading

import pytest

from src.solution import RWLock


def test_rule02_readers_wait_while_a_writer_holds_the_lock():
    """Rule 2: While a writer holds the lock, no readers [...] may hold it"""
    lock = RWLock()
    lock.acquire_write()
    started = threading.Event()
    entered = threading.Event()

    def reader():
        started.set()
        lock.acquire_read()
        entered.set()
        lock.release_read()

    threads = [threading.Thread(target=reader, daemon=True) for _ in range(2)]
    for thread in threads:
        thread.start()
    started.wait(5)
    try:
        # no reader may have the lock while the write lock is held
        assert not entered.wait(0.3)
    finally:
        lock.release_write()
        for thread in threads:
            thread.join(timeout=5)


def test_rule03_second_writer_waits_while_a_writer_holds_the_lock():
    """Rule 3: and no other writer may hold it"""
    lock = RWLock()
    lock.acquire_write()
    started = threading.Event()
    entered = threading.Event()

    def writer():
        started.set()
        lock.acquire_write()
        entered.set()
        lock.release_write()

    thread = threading.Thread(target=writer, daemon=True)
    thread.start()
    started.wait(5)
    try:
        # the second writer may not have the lock while the first one holds it
        assert not entered.wait(0.3)
    finally:
        lock.release_write()
        thread.join(timeout=5)


def test_rule07_release_write_without_a_held_write_lock_raises():
    """Rule 7: or release_write() without a matching held lock raises ValueError"""
    lock = RWLock()
    lock.acquire_write()
    lock.release_write()
    with pytest.raises(ValueError):
        lock.release_write()
    other = RWLock()
    other.acquire_read()
    with pytest.raises(ValueError):
        other.release_write()
