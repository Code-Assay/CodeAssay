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


def test_pop_and_peek_on_empty_raise_index_error():
    h = IndexedMinHeap()
    with pytest.raises(IndexError):
        h.pop()
    with pytest.raises(IndexError):
        h.peek()


def test_peek_does_not_remove():
    h = IndexedMinHeap()
    h.push("k", 4)
    assert h.peek() == ("k", 4)
    assert len(h) == 1


def test_update_can_raise_or_lower_priority():
    h = IndexedMinHeap()
    h.push("a", 1)
    h.push("b", 2)
    h.update("a", 10)
    assert h.peek() == ("b", 2)
    h.update("a", 0)
    assert h.peek() == ("a", 0)


def test_remove_arbitrary_key_keeps_heap_valid():
    h = IndexedMinHeap()
    for i, key in enumerate("abcdefg"):
        h.push(key, 10 - i)
    h.remove("d")
    assert "d" not in h and len(h) == 6
    assert [h.pop()[0] for _ in range(6)] == ["g", "f", "e", "c", "b", "a"]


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
