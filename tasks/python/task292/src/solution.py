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
