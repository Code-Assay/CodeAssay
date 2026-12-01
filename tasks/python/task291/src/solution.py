class Fenwick:
    """Binary indexed tree with point add, prefix sums, and a log-time lower bound."""

    def __init__(self, size: int) -> None:
        if isinstance(size, bool) or not isinstance(size, int) or size < 1:
            raise ValueError("size must be an int >= 1")
        self._n = size
        self._tree = [0] * (size + 1)
        self._values = [0] * size
        self._top = 1
        while self._top * 2 <= size:
            self._top *= 2

    def _check(self, index: int) -> None:
        if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < self._n:
            raise IndexError("index out of range")

    def get(self, index: int):
        self._check(index)
        return self._values[index]

    def add(self, index: int, delta) -> None:
        self._check(index)
        if self._values[index] + delta < 0:
            raise ValueError("element would become negative")
        self._values[index] += delta
        i = index + 1
        while i <= self._n:
            self._tree[i] += delta
            i += i & -i

    def prefix_sum(self, index: int):
        self._check(index)
        i = index + 1
        total = 0
        while i > 0:
            total += self._tree[i]
            i -= i & -i
        return total

    def range_sum(self, lo: int, hi: int):
        self._check(lo)
        self._check(hi)
        if lo > hi:
            raise ValueError("lo must not exceed hi")
        return self.prefix_sum(hi) - (self.prefix_sum(lo - 1) if lo else 0)

    @property
    def total(self):
        return self.prefix_sum(self._n - 1)

    def lower_bound(self, target) -> int:
        if target <= 0:
            return 0
        pos = 0
        step = self._top
        while step:
            nxt = pos + step
            if nxt <= self._n and self._tree[nxt] < target:
                pos = nxt
                target -= self._tree[nxt]
            step //= 2
        return pos if pos < self._n else self._n
