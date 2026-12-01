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


def test_unsized_operand_index_equal_to_the_result_size_is_rejected():
    sized = SparseVector.from_dense([1.0, 2.0])
    unsized = SparseVector({2: 5.0})
    with pytest.raises(IndexError):
        sized + unsized
    with pytest.raises(IndexError):
        sized.dot(unsized)
