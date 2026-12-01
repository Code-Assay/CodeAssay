import sys
import threading

import pytest

from src.solution import AtomicReference, LockFreeStack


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


def test_example_from_description():
    ref = AtomicReference(None)
    a = object()
    b = object()
    assert ref.compare_and_set(None, a) is True
    assert ref.compare_and_set(None, b) is False
    assert ref.get() is a
    assert ref.get_and_set(b) is a
    assert ref.update(lambda v: (v, 1)) == (b, 1)
    assert ref.retries == 0
    st = LockFreeStack()
    st.push(1)
    st.push(2)
    assert len(st) == 2
    assert st.pop() == 2
    assert st.pop() == 1
    with pytest.raises(IndexError):
        st.pop()


def test_update_is_retried_when_fn_changes_the_reference():
    ref = AtomicReference(10)
    calls = []

    def fn(current):
        calls.append(current)
        if len(calls) == 1:
            ref.set(20)
        return current + 1

    assert ref.update(fn) == 21
    assert calls == [10, 20]
    assert ref.retries == 1
    assert ref.get() == 21
    assert ref.update(lambda v: v + 1) == 22
    assert ref.retries == 1


def test_compare_and_set_uses_identity_not_equality():
    first = [1, 2]
    equal_copy = [1, 2]
    ref = AtomicReference(first)
    assert equal_copy == first
    assert ref.compare_and_set(equal_copy, "new") is False
    assert ref.get() is first
    assert ref.compare_and_set(first, "new") is True
    assert ref.get() == "new"
    assert ref.retries == 0


def test_get_and_set_and_set():
    ref = AtomicReference("a")
    assert ref.get_and_set("b") == "a"
    assert ref.get() == "b"
    ref.set("c")
    assert ref.get() == "c"
    assert ref.get_and_set(None) == "c"
    assert ref.get() is None
    assert ref.retries == 0


def test_concurrent_updates_never_lose_an_increment():
    ref = AtomicReference(0)
    barrier = threading.Barrier(8)

    def worker(i):
        barrier.wait()
        for _ in range(200):
            ref.update(lambda v: v + 1)

    run_threads(8, worker)
    assert ref.get() == 1600
    assert ref.retries >= 0


def test_retries_accumulate_across_several_lost_races():
    ref = AtomicReference("start")
    calls = []

    def fn(current):
        calls.append(current)
        if len(calls) <= 3:
            ref.set(object())
        return "final"

    assert ref.update(fn) == "final"
    assert ref.get() == "final"
    assert ref.retries == 3
    assert len(calls) == 4
