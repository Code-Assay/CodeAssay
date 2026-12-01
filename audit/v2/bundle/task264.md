# task264: Compare-And-Set Reference

## Description

In src/solution.py implement classes AtomicReference and LockFreeStack using only the Python standard library. AtomicReference(value: Any) holds one object. get() -> Any returns it. set(value: Any) -> None replaces it. compare_and_set(expected: Any, new: Any) -> bool replaces the held object with new only when the held object is expected, compared with the identity operator is and never with ==, and returns True when it replaced and False otherwise. get_and_set(new: Any) -> Any stores new and returns the previous object. update(fn: Callable[[Any], Any]) -> Any reads the current object, computes fn(current), and tries compare_and_set(current, result); when that fails because another thread changed the reference in between, it reads again and calls fn again, repeating until the compare_and_set succeeds, and returns the object it stored. retries is a read-only int property counting every failed compare_and_set attempt made inside update, across all callers, starting at 0. Every operation runs under one lock owned by the reference, so get, set, compare_and_set and get_and_set are each atomic. fn runs outside the lock. An exception raised by fn propagates out of update, and that update then installs nothing, so the reference keeps whatever object it holds at that moment (which another thread, or fn itself through set, may have changed in the meantime). LockFreeStack (the name refers to the compare-and-set style of its push and pop, not to a lock-free progress guarantee, since the reference itself uses a lock) is built on an AtomicReference whose value is always an immutable tuple with the top item at index 0, starting as the empty tuple (). push(item: Any) -> None and pop() -> Any read the tuple, build a new tuple, and install it with compare_and_set, retrying when another thread changed the tuple in between; pop raises IndexError when the stack is empty. __len__() -> int returns the number of items. Tests cannot see the lock or the retry loops; they observe that 8 threads each pushing 500 items and then popping 500 items see all 4,000 items exactly once and leave the stack empty, that concurrent update calls never lose an increment, and that an update whose fn changes the reference from inside is retried. Example: ref = AtomicReference(None); a = object(); b = object(); ref.compare_and_set(None, a) is True; ref.compare_and_set(None, b) is False; ref.get() is a; ref.get_and_set(b) is a; ref.update(lambda v: (v, 1)) returns (b, 1); ref.retries is 0; st = LockFreeStack(); st.push(1); st.push(2); len(st) is 2; st.pop() is 2; st.pop() is 1; st.pop() raises IndexError.

## Reference solution (src/solution.py)

```python
"""Atomic reference with compare-and-set, and a CAS-based stack built on it."""

import threading


class AtomicReference:
    def __init__(self, value):
        self._value = value
        self._retries = 0
        self._lock = threading.Lock()

    def get(self):
        with self._lock:
            return self._value

    def set(self, value):
        with self._lock:
            self._value = value

    def compare_and_set(self, expected, new):
        with self._lock:
            if self._value is expected:
                self._value = new
                return True
            return False

    def get_and_set(self, new):
        with self._lock:
            old = self._value
            self._value = new
            return old

    def update(self, fn):
        while True:
            current = self.get()
            new = fn(current)
            if self.compare_and_set(current, new):
                return new
            with self._lock:
                self._retries += 1

    @property
    def retries(self):
        with self._lock:
            return self._retries


class LockFreeStack:
    def __init__(self):
        self._ref = AtomicReference(())

    def push(self, item):
        while True:
            current = self._ref.get()
            if self._ref.compare_and_set(current, (item,) + current):
                return

    def pop(self):
        while True:
            current = self._ref.get()
            if not current:
                raise IndexError("pop from empty stack")
            if self._ref.compare_and_set(current, current[1:]):
                return current[0]

    def __len__(self):
        return len(self._ref.get())
```

## Full test suite (tests/test_solution.py)

```python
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


def test_update_fn_exception_propagates_and_leaves_value_unchanged():
    marker = object()
    ref = AtomicReference(marker)

    def bad(current):
        raise ValueError("no")

    with pytest.raises(ValueError):
        ref.update(bad)
    assert ref.get() is marker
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
```
