import pytest

from src.solution import shrink_int, shrink_int_with_stats, shrink_list


def test_already_minimal_values():
    assert shrink_int(0, lambda n: True) == 0
    assert shrink_int(1, lambda n: n >= 1) == 1
    assert shrink_list([], lambda xs: True) == []


def test_negative_values_shrink_toward_zero():
    assert shrink_int(-1000, lambda n: n <= -37) == -37
    assert shrink_int(-7, lambda n: n < 0) == -1


def test_type_errors():
    with pytest.raises(TypeError):
        shrink_int(5, "not callable")
    with pytest.raises(TypeError):
        shrink_int(True, lambda n: True)
    with pytest.raises(TypeError):
        shrink_int(2.5, lambda n: True)
    with pytest.raises(TypeError):
        shrink_list([1], None)


def test_shrink_list_removes_chunks_then_shrinks_elements():
    assert shrink_list([1, 2, 3, 4, 5, 6, 7, 8], lambda xs: len(xs) >= 3) == [0, 0, 0]
    assert shrink_list([10, 20, 30], lambda xs: 30 in xs) == [30]


def test_shrink_list_bool_elements_are_not_shrunk():
    assert shrink_list([True, 5], lambda xs: len(xs) == 2) == [True, 0]


def test_negative_values_halve_toward_zero_with_exact_call_counts():
    assert shrink_int_with_stats(-20, lambda n: n <= -10) == (-10, 4)
    assert shrink_int_with_stats(-7, lambda n: n <= -3) == (-3, 4)
    assert shrink_int(-1, lambda n: True) == 0


def test_chunk_removal_restarts_from_the_largest_size():
    assert shrink_list(list(range(1, 10)), lambda items: sum(items) >= 11) == [2, 9]
