import math

import pytest

from src.solution import SparseVector


def test_subtraction_and_scalar_multiplication():
    v = SparseVector.from_dense([1, 0, 3])
    w = SparseVector.from_dense([0, 2, 1])
    assert (v - w).to_dense() == [1.0, -2.0, 2.0]
    assert (v * 2).to_dense() == [2.0, 0.0, 6.0]
    assert (v * 2).size == 3
    assert v.dot(w) == 3.0


def test_single_entry_without_size_uses_max_index_plus_one():
    v = SparseVector({3: 2.5})
    assert v.to_dense() == [0.0, 0.0, 0.0, 2.5]
    assert v[3] == 2.5 and v[100] == 0.0
    assert v.norm() == 2.5
    assert len(v) == 1


def test_adding_non_vector_raises_type_error():
    v = SparseVector({0: 1}, size=3)
    with pytest.raises(TypeError):
        v + [1, 0, 0]
    with pytest.raises(TypeError):
        v - 1
    with pytest.raises(TypeError):
        v.dot({0: 1})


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


def test_result_size_rule():
    sized = SparseVector({0: 1}, size=4)
    unsized = SparseVector({2: 1})
    assert (sized + unsized).size == 4
    assert (unsized + sized).size == 4
    assert (unsized - SparseVector({0: 1})).size is None
    assert (sized + unsized).to_dense() == [1.0, 0.0, 1.0, 0.0]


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


def test_dot_multiplies_values_not_divides():
    v = SparseVector({0: 1.0, 3: 2.0}, 5)
    w = SparseVector({3: 4.0}, 5)
    assert v.dot(w) == 8.0
    assert w.dot(v) == 8.0


def test_unsized_operand_index_equal_to_the_result_size_is_rejected():
    sized = SparseVector.from_dense([1.0, 2.0])
    unsized = SparseVector({2: 5.0})
    with pytest.raises(IndexError):
        sized + unsized
    with pytest.raises(IndexError):
        sized.dot(unsized)
