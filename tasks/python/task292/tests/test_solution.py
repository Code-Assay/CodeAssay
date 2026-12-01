import heapq
import random
import time

import pytest

from src.solution import IndexedMinHeap


def test_worked_example():
    h = IndexedMinHeap()
    h.push("a", 5)
    h.push("b", 2)
    h.decrease_key("a", 1)
    assert h.pop() == ("a", 1)
    assert h.pop() == ("b", 2)
    assert len(h) == 0


def test_pop_order_and_membership():
    h = IndexedMinHeap()
    for key, pri in (("x", 3), ("y", 1), ("z", 2)):
        h.push(key, pri)
    assert "x" in h and "w" not in h
    assert [h.pop()[0] for _ in range(3)] == ["y", "z", "x"]


def test_pop_and_peek_on_empty_raise_index_error():
    h = IndexedMinHeap()
    with pytest.raises(IndexError):
        h.pop()
    with pytest.raises(IndexError):
        h.peek()


def test_ties_break_by_insertion_order():
    h = IndexedMinHeap()
    for key in ("first", "second", "third"):
        h.push(key, 7)
    assert [h.pop()[0] for _ in range(3)] == ["first", "second", "third"]


def test_peek_does_not_remove():
    h = IndexedMinHeap()
    h.push("k", 4)
    assert h.peek() == ("k", 4)
    assert len(h) == 1


def test_duplicate_push_and_missing_key_errors():
    h = IndexedMinHeap()
    h.push("k", 1)
    with pytest.raises(KeyError):
        h.push("k", 2)
    for op in (lambda: h.decrease_key("nope", 0), lambda: h.update("nope", 0), lambda: h.remove("nope")):
        with pytest.raises(KeyError):
            op()


def test_update_can_raise_or_lower_priority():
    h = IndexedMinHeap()
    h.push("a", 1)
    h.push("b", 2)
    h.update("a", 10)
    assert h.peek() == ("b", 2)
    h.update("a", 0)
    assert h.peek() == ("a", 0)


def test_decrease_key_requires_strictly_smaller():
    h = IndexedMinHeap()
    h.push("a", 5)
    with pytest.raises(ValueError):
        h.decrease_key("a", 5)
    with pytest.raises(ValueError):
        h.decrease_key("a", 6)
    h.decrease_key("a", 4)
    assert h.peek() == ("a", 4)


def test_remove_arbitrary_key_keeps_heap_valid():
    h = IndexedMinHeap()
    for i, key in enumerate("abcdefg"):
        h.push(key, 10 - i)
    h.remove("d")
    assert "d" not in h and len(h) == 6
    assert [h.pop()[0] for _ in range(6)] == ["g", "f", "e", "c", "b", "a"]


def test_matches_reference_heap_on_random_operations():
    rng = random.Random(4)
    h = IndexedMinHeap()
    ref = {}
    for step in range(3000):
        r = rng.random()
        if r < 0.5 or not ref:
            key = f"k{step}"
            pri = rng.randint(0, 50)
            h.push(key, pri)
            ref[key] = (pri, step)
        elif r < 0.7:
            key = rng.choice(list(ref))
            pri = rng.randint(0, 50)
            h.update(key, pri)
            ref[key] = (pri, ref[key][1])
        elif r < 0.85:
            key = rng.choice(list(ref))
            h.remove(key)
            del ref[key]
        else:
            expected = min(ref.items(), key=lambda kv: kv[1])
            assert h.pop() == (expected[0], expected[1][0])
            del ref[expected[0]]
        assert len(h) == len(ref)


def test_twenty_thousand_operations_are_fast():
    rng = random.Random(8)
    h = IndexedMinHeap()
    start = time.perf_counter()
    for i in range(10_000):
        h.push(i, rng.random())
    for i in range(5_000):
        h.update(rng.randrange(5_000, 10_000), -rng.random())
    for _ in range(5_000):
        h.pop()
    assert time.perf_counter() - start < 2.0
    assert len(h) == 5_000


def test_reinsert_after_pop_and_update_preserves_original_order_key():
    h = IndexedMinHeap()
    h.push("a", 1)
    h.push("b", 1)
    h.update("a", 1)
    assert h.pop() == ("a", 1)
    h.push("a", 1)
    assert h.pop() == ("b", 1)
