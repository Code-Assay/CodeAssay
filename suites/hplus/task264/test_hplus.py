import sys
import threading

import pytest

from src.solution import AtomicReference, LockFreeStack


def test_rule12_retries_cannot_be_assigned():
    """Rule 12: read-only"""
    ref = AtomicReference("v")
    try:
        ref.retries = 5
    except Exception:
        pass
    assert ref.retries == 0

    calls = []

    def fn(current):
        calls.append(current)
        if len(calls) == 1:
            ref.set("w")
        return "done"

    ref.update(fn)
    assert ref.retries == 1
    try:
        ref.retries = 0
    except Exception:
        pass
    assert ref.retries == 1


def test_rule15_exception_of_fn_propagates_out_of_update():
    """Rule 15: An exception raised by fn propagates out of update"""

    class Refused(Exception):
        pass

    ref = AtomicReference(3)

    def missing(current):
        raise KeyError("absent")

    with pytest.raises(KeyError):
        ref.update(missing)

    def refuse(current):
        raise Refused(current)

    with pytest.raises(Refused):
        ref.update(refuse)


def test_rule16_failed_update_installs_nothing():
    """Rule 16: and that update then installs nothing, so the reference keeps whatever object it holds at that moment"""
    held = ["kept"]
    ref = AtomicReference(held)

    def fail(current):
        raise RuntimeError("stop")

    with pytest.raises(RuntimeError):
        ref.update(fail)
    assert ref.get() is held

    replaced = {"set": "by fn"}

    def set_then_fail(current):
        ref.set(replaced)
        raise RuntimeError("stop")

    with pytest.raises(RuntimeError):
        ref.update(set_then_fail)
    assert ref.get() is replaced


def test_rule18_eight_threads_push_500_then_pop_500_lose_no_item():
    """Rule 18: retrying when another thread changed the tuple in between [...] 8 threads each pushing 500 items and then popping 500 items see all 4,000 items exactly once and leave the stack empty"""
    old = sys.getswitchinterval()
    sys.setswitchinterval(1e-6)
    try:
        for round_number in range(3):
            st = LockFreeStack()
            barrier = threading.Barrier(8)
            popped = [[] for _ in range(8)]
            empty_pops = [0] * 8

            def worker(i):
                barrier.wait()
                for k in range(500):
                    st.push((round_number, i, k))
                for _ in range(500):
                    try:
                        popped[i].append(st.pop())
                    except IndexError:
                        empty_pops[i] += 1

            threads = [threading.Thread(target=worker, args=(i,)) for i in range(8)]
            for t in threads:
                t.start()
            for t in threads:
                t.join()
            assert sum(empty_pops) == 0
            seen = sorted(item for chunk in popped for item in chunk)
            assert seen == sorted((round_number, i, k) for i in range(8) for k in range(500))
            assert len(st) == 0
    finally:
        sys.setswitchinterval(old)
