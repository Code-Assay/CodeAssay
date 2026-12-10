import pytest

from src.solution import SparseVector


def test_rule01_constructor_stores_int_entries_as_floats():
    """Rule 1: stores only nonzero entries as floats"""
    v = SparseVector({1: 7, 4: -2})
    assert v[1] == 7.0 and isinstance(v[1], float)
    assert v[4] == -2.0 and isinstance(v[4], float)


def test_rule03_index_that_is_not_an_int_raises_type_error():
    """Rule 3: Every index must be an int [...] otherwise TypeError"""
    v = SparseVector({1: 2.0}, size=4)
    with pytest.raises(TypeError):
        v[1.0]
    with pytest.raises(TypeError):
        v[2.5] = 1.0
    with pytest.raises(TypeError):
        SparseVector({"1": 2.0})
    with pytest.raises(TypeError):
        SparseVector({1.0: 2.0}, size=3)


def test_rule04_bool_index_raises_type_error():
    """Rule 4: that is not a bool"""
    v = SparseVector({0: 1.0, 1: 2.0}, size=3)
    with pytest.raises(TypeError):
        v[True]
    with pytest.raises(TypeError):
        v[False] = 4.0
    with pytest.raises(TypeError):
        SparseVector({True: 1.0})


def test_rule05_negative_index_raises_index_error():
    """Rule 5: a negative index raises IndexError"""
    sized = SparseVector({1: 2.0}, size=4)
    with pytest.raises(IndexError):
        sized[-2]
    with pytest.raises(IndexError):
        sized[-4] = 1.0
    with pytest.raises(IndexError):
        SparseVector({-3: 1.0}, size=4)
    unsized = SparseVector({1: 2.0})
    with pytest.raises(IndexError):
        unsized[-1] = 3.0


def test_rule06_index_equal_to_or_beyond_size_raises_index_error():
    """Rule 6: when size is not None an index greater than or equal to size raises IndexError"""
    v = SparseVector({1: 2.0}, size=5)
    with pytest.raises(IndexError):
        v[5]
    with pytest.raises(IndexError):
        v[9]
    with pytest.raises(IndexError):
        v[5] = 1.0
    with pytest.raises(IndexError):
        SparseVector({7: 1.0}, size=7)


def test_rule07_value_that_is_not_a_number_raises_type_error():
    """Rule 7: a value that is not an int or a float [...] raises TypeError"""
    v = SparseVector(size=3)
    with pytest.raises(TypeError):
        v[0] = "2.5"
    with pytest.raises(TypeError):
        v[1] = None
    with pytest.raises(TypeError):
        SparseVector({2: [1.0]})
    with pytest.raises(TypeError):
        SparseVector({0: "3"}, size=2)


def test_rule08_bool_value_raises_type_error():
    """Rule 8: (bool included)"""
    v = SparseVector(size=3)
    with pytest.raises(TypeError):
        v[0] = True
    with pytest.raises(TypeError):
        v[1] = False
    with pytest.raises(TypeError):
        SparseVector({2: False}, size=3)


def test_rule12_reading_an_entry_applies_the_index_checks():
    """Rule 12: after the same index checks"""
    v = SparseVector({1: 2.0}, size=4)
    with pytest.raises(IndexError):
        v[4]
    with pytest.raises(IndexError):
        v[-2]
    with pytest.raises(TypeError):
        v[1.5]
    with pytest.raises(TypeError):
        v[True]


def test_rule15_assignment_applies_the_checks():
    """Rule 15: with the same checks"""
    v = SparseVector({1: 2.0}, size=4)
    with pytest.raises(IndexError):
        v[6] = 1.0
    with pytest.raises(IndexError):
        v[-1] = 1.0
    with pytest.raises(TypeError):
        v[2.0] = 1.0
    with pytest.raises(TypeError):
        v[False] = 1.0
    with pytest.raises(TypeError):
        v[0] = "x"
    with pytest.raises(TypeError):
        v[0] = True


def test_rule18_to_dense_holds_floats_also_where_no_entry_is_stored():
    """Rule 18: to_dense() returns a list of floats"""
    sized = SparseVector({1: 3.5}, size=4).to_dense()
    assert sized == [0.0, 3.5, 0.0, 0.0]
    assert isinstance(sized, list)
    assert all(isinstance(x, float) for x in sized)
    unsized = SparseVector({2: -1.25}).to_dense()
    assert unsized == [0.0, 0.0, -1.25]
    assert all(isinstance(x, float) for x in unsized)


def test_rule20_vector_without_size_has_dense_length_largest_index_plus_one():
    """Rule 20: or of length max stored index + 1 when size is None"""
    assert SparseVector({1: 4.0, 6: -1.5}).to_dense() == [0.0, 4.0, 0.0, 0.0, 0.0, 0.0, -1.5]
    assert SparseVector({0: 2.0}).to_dense() == [2.0]
    v = SparseVector({2: 1.0, 5: 1.0})
    v[5] = 0
    assert v.to_dense() == [0.0, 0.0, 1.0]


def test_rule28_operand_that_is_not_a_sparse_vector_raises_type_error():
    """Rule 28: w must be a SparseVector, otherwise TypeError"""
    v = SparseVector({1: 2.0})
    for other in ({1: 2.0}, [0.0, 2.0], 3.5, None, "v"):
        with pytest.raises(TypeError):
            v + other
        with pytest.raises(TypeError):
            v - other


def test_rule30_result_takes_the_size_of_the_one_sized_operand():
    """Rule 30: when exactly one is set the result takes it"""
    sized = SparseVector({1: 2.0}, size=6)
    unsized = SparseVector({3: 1.0})
    assert (sized + unsized).size == 6
    assert (unsized + sized).size == 6
    assert (sized - unsized).size == 6
    assert (unsized - sized).size == 6
    assert (unsized + sized).to_dense() == [0.0, 2.0, 0.0, 1.0, 0.0, 0.0]


def test_rule32_result_of_two_vectors_without_size_has_no_size():
    """Rule 32: when neither is set the result size is None"""
    a = SparseVector({0: 1.0, 4: 2.0})
    b = SparseVector({2: 3.0})
    assert (a + b).size is None
    assert (a - b).size is None
    assert (SparseVector() + SparseVector()).size is None


def test_rule35_dot_returns_a_float():
    """Rule 35: as a float"""
    v = SparseVector({0: 2, 3: 4}, size=5)
    w = SparseVector({1: 5, 2: 6}, size=5)
    nothing_shared = v.dot(w)
    assert nothing_shared == 0.0 and isinstance(nothing_shared, float)
    shared = SparseVector({0: 3}, size=5).dot(SparseVector({0: 2}, size=5))
    assert shared == 6.0 and isinstance(shared, float)


def test_rule38_scalar_that_is_not_a_number_raises_type_error():
    """Rule 38: which must be an int or a float"""
    empty = SparseVector(size=3)
    with pytest.raises(TypeError):
        empty * "2"
    with pytest.raises(TypeError):
        empty * None
    with pytest.raises(TypeError):
        "2" * empty
    with pytest.raises(TypeError):
        SparseVector({0: 1.5}, size=2) * [2]
