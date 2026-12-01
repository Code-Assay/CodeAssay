import math


def _check_number(x) -> None:
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError("value must be an int or a float")


class SparseVector:
    """Vector that stores only its nonzero entries."""

    def __init__(self, entries: dict[int, float] | None = None, size: int | None = None) -> None:
        self.size = size
        self._data: dict[int, float] = {}
        for i, x in (entries or {}).items():
            self[i] = x

    def _check_index(self, i) -> None:
        if isinstance(i, bool) or not isinstance(i, int):
            raise TypeError("index must be an int")
        if i < 0 or (self.size is not None and i >= self.size):
            raise IndexError(f"index {i} out of range")

    def __getitem__(self, i: int) -> float:
        self._check_index(i)
        return self._data.get(i, 0.0)

    def __setitem__(self, i: int, x: float) -> None:
        self._check_index(i)
        _check_number(x)
        if x == 0:
            self._data.pop(i, None)
        else:
            self._data[i] = float(x)

    def __len__(self) -> int:
        return len(self._data)

    @property
    def nnz(self) -> int:
        return len(self._data)

    def to_dense(self) -> list[float]:
        length = self.size if self.size is not None else (max(self._data, default=-1) + 1)
        return [self._data.get(i, 0.0) for i in range(length)]

    @classmethod
    def from_dense(cls, values: list[float]) -> "SparseVector":
        return cls(dict(enumerate(values)), size=len(values))

    def _joint_size(self, other: "SparseVector") -> int | None:
        if not isinstance(other, SparseVector):
            raise TypeError("operand must be a SparseVector")
        if self.size is not None and other.size is not None and self.size != other.size:
            raise ValueError("size mismatch")
        size = self.size if self.size is not None else other.size
        if size is not None:
            for v in (self, other):
                if v.size is None and any(i >= size for i in v._data):
                    raise IndexError("unsized operand has an index beyond the result size")
        return size

    def _combine(self, other: "SparseVector", sign: int) -> "SparseVector":
        size = self._joint_size(other)
        indices = set(self._data) | set(other._data)
        return SparseVector({i: self._data.get(i, 0.0) + sign * other._data.get(i, 0.0) for i in indices}, size)

    def __add__(self, other: "SparseVector") -> "SparseVector":
        return self._combine(other, 1)

    def __sub__(self, other: "SparseVector") -> "SparseVector":
        return self._combine(other, -1)

    def __mul__(self, scalar: float) -> "SparseVector":
        _check_number(scalar)
        return SparseVector({i: x * scalar for i, x in self._data.items()}, self.size)

    __rmul__ = __mul__

    def dot(self, other: "SparseVector") -> float:
        self._joint_size(other)
        return float(sum(x * other._data[i] for i, x in self._data.items() if i in other._data))

    def norm(self) -> float:
        return math.sqrt(sum(x * x for x in self._data.values()))
