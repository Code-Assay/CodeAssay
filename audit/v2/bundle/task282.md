# task282: Sparse Vector Arithmetic

## Description

Implement class SparseVector(entries: dict[int, float] | None = None, size: int | None = None) that stores only nonzero entries as floats in a dict from index to value; an entry whose value equals 0 is dropped. Every index must be an int that is not a bool, otherwise TypeError; a negative index raises IndexError, and when size is not None an index greater than or equal to size raises IndexError; a value that is not an int or a float (bool included) raises TypeError. The attribute size holds the given size or None. v[i] returns the stored value or 0.0 for an absent index, after the same index checks. v[i] = x stores float(x) when x != 0 and deletes the entry when x == 0, with the same checks. len(v) and the property nnz both return the number of stored entries. to_dense() returns a list of floats of length size, or of length max stored index + 1 when size is None (an empty vector with size None gives []). The classmethod from_dense(values: list[float]) builds a vector with size len(values), dropping zeros. v + w and v - w return a new SparseVector whose entries are the elementwise sum or difference with zero results dropped; w must be a SparseVector, otherwise TypeError. The result size follows this rule: when both sizes are set they must be equal, otherwise ValueError; when exactly one is set the result takes it, and an index stored in the unsized operand that is greater than or equal to that size raises IndexError; when neither is set the result size is None. v.dot(w) applies the same operand and size rules and returns the sum of the products over the indices stored in both, as a float. v * scalar and scalar * v multiply every entry by scalar, which must be an int or a float (bool included raises TypeError); multiplying by 0 gives an empty vector of the same size. v.norm() returns math.sqrt of the sum of the squared entries, 0.0 for an empty vector. Worked example: v = SparseVector({0: 1, 2: 3, 4: 0}, size=5) has len(v) == 2, v[4] == 0.0, and v.to_dense() == [1.0, 0.0, 3.0, 0.0, 0.0]; w = SparseVector.from_dense([1, 1, 0, 0, 2]) gives (v + w).to_dense() == [2.0, 1.0, 3.0, 0.0, 2.0], v.dot(w) == 1.0, and v.norm() == math.sqrt(10).

## Reference solution (src/solution.py)

```python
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
```

## Full test suite (tests/test_solution.py)

```python
import math

import pytest

from src.solution import SparseVector


def test_worked_example_from_description():
    v = SparseVector({0: 1, 2: 3, 4: 0}, size=5)
    assert len(v) == 2
    assert v[4] == 0.0
    assert v.to_dense() == [1.0, 0.0, 3.0, 0.0, 0.0]
    w = SparseVector.from_dense([1, 1, 0, 0, 2])
    assert (v + w).to_dense() == [2.0, 1.0, 3.0, 0.0, 2.0]
    assert v.dot(w) == 1.0
    assert v.norm() == pytest.approx(math.sqrt(10))


def test_subtraction_and_scalar_multiplication():
    v = SparseVector.from_dense([1, 0, 3])
    w = SparseVector.from_dense([0, 2, 1])
    assert (v - w).to_dense() == [1.0, -2.0, 2.0]
    assert (v * 2).to_dense() == [2.0, 0.0, 6.0]
    assert (v * 2).size == 3
    assert v.dot(w) == 3.0


def test_empty_vector():
    v = SparseVector()
    assert len(v) == 0 and v.nnz == 0
    assert v.size is None
    assert v.to_dense() == []
    assert v.norm() == 0.0
    assert v.dot(SparseVector({3: 2.0})) == 0.0
    assert SparseVector({}, size=2).to_dense() == [0.0, 0.0]


def test_single_entry_without_size_uses_max_index_plus_one():
    v = SparseVector({3: 2.5})
    assert v.to_dense() == [0.0, 0.0, 0.0, 2.5]
    assert v[3] == 2.5 and v[100] == 0.0
    assert v.norm() == 2.5
    assert len(v) == 1


def test_size_mismatch_raises_value_error():
    v = SparseVector({0: 1}, size=3)
    w = SparseVector({0: 1}, size=4)
    with pytest.raises(ValueError):
        v + w
    with pytest.raises(ValueError):
        v - w
    with pytest.raises(ValueError):
        v.dot(w)


def test_adding_non_vector_raises_type_error():
    v = SparseVector({0: 1}, size=3)
    with pytest.raises(TypeError):
        v + [1, 0, 0]
    with pytest.raises(TypeError):
        v - 1
    with pytest.raises(TypeError):
        v.dot({0: 1})


def test_setitem_stores_deletes_and_converts_to_float():
    v = SparseVector(size=4)
    v[1] = 5
    assert v[1] == 5.0 and isinstance(v[1], float) and len(v) == 1
    v[1] = 0
    assert len(v) == 0 and v[1] == 0.0
    v[3] = -2.0
    v[3] = 0.0
    assert v.to_dense() == [0.0, 0.0, 0.0, 0.0]


def test_index_errors_and_boundary():
    v = SparseVector({0: 1}, size=3)
    assert v[2] == 0.0
    with pytest.raises(IndexError):
        v[3]
    with pytest.raises(IndexError):
        v[-1]
    with pytest.raises(IndexError):
        v[3] = 1.0
    with pytest.raises(IndexError):
        SparseVector()[-1]


def test_cancelling_entries_are_dropped_from_the_result():
    v = SparseVector({0: 2, 1: 3}, size=2)
    w = SparseVector({0: -2, 1: 1}, size=2)
    total = v + w
    assert len(total) == 1
    assert total.to_dense() == [0.0, 4.0]
    diff = v - SparseVector({1: 3}, size=2)
    assert len(diff) == 1 and diff.to_dense() == [2.0, 0.0]


def test_result_size_rule():
    sized = SparseVector({0: 1}, size=4)
    unsized = SparseVector({2: 1})
    assert (sized + unsized).size == 4
    assert (unsized + sized).size == 4
    assert (unsized - SparseVector({0: 1})).size is None
    assert (sized + unsized).to_dense() == [1.0, 0.0, 1.0, 0.0]


def test_scalar_rules():
    v = SparseVector({0: 1.5, 2: -2}, size=3)
    zero = v * 0
    assert len(zero) == 0 and zero.size == 3
    assert (3 * v).to_dense() == [4.5, 0.0, -6.0]
    with pytest.raises(TypeError):
        v * "2"
    with pytest.raises(TypeError):
        v * True


def test_constructor_validation():
    with pytest.raises(IndexError):
        SparseVector({-1: 1.0})
    with pytest.raises(IndexError):
        SparseVector({2: 1.0}, size=2)
    with pytest.raises(TypeError):
        SparseVector({0: "1"})
    with pytest.raises(TypeError):
        SparseVector({0: True})
    with pytest.raises(TypeError):
        SparseVector({0.5: 1.0})


def test_nnz_and_from_dense_drop_zeros():
    v = SparseVector.from_dense([0, 0, 1, 0, 2.5, 0])
    assert v.nnz == 2 and len(v) == 2
    assert v.size == 6
    assert v.to_dense() == [0.0, 0.0, 1.0, 0.0, 2.5, 0.0]
    assert SparseVector.from_dense([]).size == 0
    assert SparseVector({0: 3, 1: 4}).norm() == 5.0


def test_dot_multiplies_values_not_divides():
    v = SparseVector({0: 1.0, 3: 2.0}, 5)
    w = SparseVector({3: 4.0}, 5)
    assert v.dot(w) == 8.0
    assert w.dot(v) == 8.0


def test_unsized_operand_index_beyond_the_sized_operand_raises_index_error():
    sized = SparseVector({0: 1}, size=2)
    unsized = SparseVector({5: 1})
    for op in (lambda: sized + unsized, lambda: unsized - sized, lambda: sized.dot(unsized), lambda: unsized.dot(sized)):
        with pytest.raises(IndexError):
            op()
    assert sized.dot(SparseVector({1: 3})) == 0.0
    assert (sized + SparseVector({1: 3})).to_dense() == [1.0, 3.0]
```
