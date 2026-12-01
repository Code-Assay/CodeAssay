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


def test_eight_threads_push_500_then_pop_500_see_every_item_once():
    st = LockFreeStack()
    barrier = threading.Barrier(8)
    popped = [None] * 8

    def worker(i):
        barrier.wait()
        for k in range(500):
            st.push(i * 1000 + k)
        popped[i] = [st.pop() for _ in range(500)]

    run_threads(8, worker)
    seen = sorted(item for chunk in popped for item in chunk)
    assert len(seen) == 4000
    assert seen == sorted(i * 1000 + k for i in range(8) for k in range(500))
    assert len(st) == 0
    with pytest.raises(IndexError):
        st.pop()


def test_pop_from_empty_stack_raises_index_error():
    st = LockFreeStack()
    assert len(st) == 0
    with pytest.raises(IndexError):
        st.pop()
    st.push("x")
    assert st.pop() == "x"
    with pytest.raises(IndexError):
        st.pop()
    assert len(st) == 0


def test_update_fn_exception_propagates_and_leaves_value_unchanged():
    marker = object()
    ref = AtomicReference(marker)

    def bad(current):
        raise ValueError("no")

    with pytest.raises(ValueError):
        ref.update(bad)
    assert ref.get() is marker
    assert ref.retries == 0


def test_stack_is_last_in_first_out_and_len_tracks_items():
    st = LockFreeStack()
    for i in range(50):
        st.push(i)
        assert len(st) == i + 1
    assert [st.pop() for _ in range(50)] == list(range(49, -1, -1))
    assert len(st) == 0
    st.push("a")
    st.push("b")
    assert st.pop() == "b"
    st.push("c")
    assert st.pop() == "c"
    assert st.pop() == "a"


def test_concurrent_pops_succeed_exactly_once_per_item():
    st = LockFreeStack()
    for i in range(100):
        st.push(i)
    barrier = threading.Barrier(8)
    got = [None] * 8
    failures = [0] * 8

    def worker(i):
        barrier.wait()
        got[i] = []
        for _ in range(40):
            try:
                got[i].append(st.pop())
            except IndexError:
                failures[i] += 1

    run_threads(8, worker)
    seen = sorted(item for chunk in got for item in chunk)
    assert seen == list(range(100))
    assert sum(failures) == 8 * 40 - 100
    assert len(st) == 0
