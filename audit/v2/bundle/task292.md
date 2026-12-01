# task292: Indexed Priority Queue

## Description

Implement class IndexedMinHeap() that maps hashable keys to comparable priorities and supports: push(key, priority) which inserts and raises KeyError when the key is already present; pop() -> (key, priority) which removes and returns the entry with the smallest priority, breaking ties by insertion order (the earlier pushed key first); peek() -> (key, priority) without removing; decrease_key(key, priority) which raises KeyError when the key is absent and ValueError when priority is not strictly smaller than the current one; update(key, priority) which sets any priority for a present key (KeyError when absent); remove(key) which deletes an arbitrary present key (KeyError when absent); membership with the in operator; and len(). pop() and peek() on an empty queue raise IndexError. Every operation must run in O(log n) or better using a heap plus a dict from key to heap position (no linear scans of the heap; a test runs 20,000 mixed operations within 2 seconds). Insertion order is tracked with a counter so ties are deterministic. Example: h = IndexedMinHeap(); h.push('a', 5); h.push('b', 2); h.decrease_key('a', 1); h.pop() == ('a', 1); h.pop() == ('b', 2); len(h) == 0.

## Reference solution (src/solution.py)

```python
class IndexedMinHeap:
    """Binary min-heap with a key -> position map for O(log n) updates."""

    def __init__(self) -> None:
        self._heap: list = []      # entries [priority, order, key]
        self._pos: dict = {}       # key -> index in _heap
        self._counter = 0

    def __len__(self) -> int:
        return len(self._heap)

    def __contains__(self, key) -> bool:
        return key in self._pos

    def _less(self, i: int, j: int) -> bool:
        return self._heap[i][:2] < self._heap[j][:2]

    def _swap(self, i: int, j: int) -> None:
        self._heap[i], self._heap[j] = self._heap[j], self._heap[i]
        self._pos[self._heap[i][2]] = i
        self._pos[self._heap[j][2]] = j

    def _sift_up(self, i: int) -> None:
        while i > 0:
            parent = (i - 1) // 2
            if not self._less(i, parent):
                break
            self._swap(i, parent)
            i = parent

    def _sift_down(self, i: int) -> None:
        n = len(self._heap)
        while True:
            left, right, smallest = 2 * i + 1, 2 * i + 2, i
            if left < n and self._less(left, smallest):
                smallest = left
            if right < n and self._less(right, smallest):
                smallest = right
            if smallest == i:
                return
            self._swap(i, smallest)
            i = smallest

    def push(self, key, priority) -> None:
        if key in self._pos:
            raise KeyError(key)
        self._heap.append([priority, self._counter, key])
        self._counter += 1
        self._pos[key] = len(self._heap) - 1
        self._sift_up(len(self._heap) - 1)

    def peek(self):
        if not self._heap:
            raise IndexError("peek from an empty queue")
        entry = self._heap[0]
        return entry[2], entry[0]

    def pop(self):
        key, priority = self.peek()
        self.remove(key)
        return key, priority

    def remove(self, key) -> None:
        if key not in self._pos:
            raise KeyError(key)
        i = self._pos.pop(key)
        last = self._heap.pop()
        if i < len(self._heap):
            self._heap[i] = last
            self._pos[last[2]] = i
            self._sift_up(i)
            self._sift_down(i)

    def update(self, key, priority) -> None:
        if key not in self._pos:
            raise KeyError(key)
        i = self._pos[key]
        self._heap[i][0] = priority
        self._sift_up(i)
        self._sift_down(i)

    def decrease_key(self, key, priority) -> None:
        if key not in self._pos:
            raise KeyError(key)
        if not priority < self._heap[self._pos[key]][0]:
            raise ValueError("new priority must be smaller")
        self.update(key, priority)
```

## Full test suite (tests/test_solution.py)

```python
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
```
