class SegmentTree:
    """Iterative segment tree over a fixed-size array with range sums."""

    def __init__(self, values: list) -> None:
        if not isinstance(values, list) or not values:
            raise ValueError("values must be a non-empty list")
        for v in values:
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                raise TypeError("values must be numbers")
        self._n = len(values)
        self._size = 1
        while self._size < self._n:
            self._size *= 2
        self._tree = [0] * (2 * self._size)
        self._tree[self._size:self._size + self._n] = values
        for i in range(self._size - 1, 0, -1):
            self._tree[i] = self._tree[2 * i] + self._tree[2 * i + 1]

    def _check(self, index: int) -> None:
        if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < self._n:
            raise IndexError("index out of range")

    def set(self, index: int, value) -> None:
        self._check(index)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("value must be a number")
        i = index + self._size
        self._tree[i] = value
        i //= 2
        while i:
            self._tree[i] = self._tree[2 * i] + self._tree[2 * i + 1]
            i //= 2

    def add(self, index: int, delta) -> None:
        if isinstance(delta, bool) or not isinstance(delta, (int, float)):
            raise TypeError("delta must be a number")
        self.set(index, self.get(index) + delta)

    def get(self, index: int):
        self._check(index)
        return self._tree[index + self._size]

    def query(self, lo: int, hi: int):
        for bound in (lo, hi):
            if isinstance(bound, bool) or not isinstance(bound, int):
                raise ValueError("lo and hi must be ints")
        if lo > hi or lo < 0 or hi > self._n:
            raise ValueError("invalid range")
        total = 0
        lo += self._size
        hi += self._size
        while lo < hi:
            if lo & 1:
                total += self._tree[lo]
                lo += 1
            if hi & 1:
                hi -= 1
                total += self._tree[hi]
            lo //= 2
            hi //= 2
        return total

    @property
    def total(self):
        return self._tree[1]

    def lowest_prefix(self, target) -> int:
        if self._tree[1] < target:
            return -1
        i = 1
        while i < self._size:
            if self._tree[2 * i] >= target:
                i = 2 * i
            else:
                target -= self._tree[2 * i]
                i = 2 * i + 1
        return i - self._size
