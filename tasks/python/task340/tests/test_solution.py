import pytest

from src.solution import shrink_int, shrink_int_with_stats, shrink_list


def test_worked_examples():
    assert shrink_int(1000, lambda n: n >= 37) == 37
    assert shrink_int_with_stats(8, lambda n: n >= 3) == (3, 5)
    assert shrink_list([5, 9, 12, 3], lambda xs: sum(xs) >= 20) == [8, 12]


def test_already_minimal_values():
    assert shrink_int(0, lambda n: True) == 0
    assert shrink_int(1, lambda n: n >= 1) == 1
    assert shrink_list([], lambda xs: True) == []


def test_value_that_does_not_fail_raises_value_error():
    with pytest.raises(ValueError):
        shrink_int(10, lambda n: n > 100)
    with pytest.raises(ValueError):
        shrink_list([1], lambda xs: False)


def test_negative_values_shrink_toward_zero():
    assert shrink_int(-1000, lambda n: n <= -37) == -37
    assert shrink_int(-7, lambda n: n < 0) == -1


def test_call_count_is_deterministic():
    result, calls = shrink_int_with_stats(1000, lambda n: n >= 37)
    assert result == 37
    assert calls == 32


def test_type_errors():
    with pytest.raises(TypeError):
        shrink_int(5, "not callable")
    with pytest.raises(TypeError):
        shrink_int(True, lambda n: True)
    with pytest.raises(TypeError):
        shrink_int(2.5, lambda n: True)
    with pytest.raises(TypeError):
        shrink_list([1], None)


def test_halving_stops_at_first_passing_candidate():
    # 100 -> 50 fails (True), 25 passes (False): then steps down 49, 48, ... until 30
    assert shrink_int(100, lambda n: n >= 30) == 30


def test_shrink_list_removes_chunks_then_shrinks_elements():
    assert shrink_list([1, 2, 3, 4, 5, 6, 7, 8], lambda xs: len(xs) >= 3) == [0, 0, 0]
    assert shrink_list([10, 20, 30], lambda xs: 30 in xs) == [30]


def test_shrink_list_does_not_mutate_input_and_keeps_non_ints():
    items = ["a", 4, "b", 6]
    result = shrink_list(items, lambda xs: any(isinstance(x, str) for x in xs) and sum(x for x in xs if isinstance(x, int)) >= 6)
    assert items == ["a", 4, "b", 6]
    assert result == ["b", 6]


def test_shrink_list_bool_elements_are_not_shrunk():
    assert shrink_list([True, 5], lambda xs: len(xs) == 2) == [True, 0]


def test_large_value_with_few_calls():
    result, calls = shrink_int_with_stats(10**9, lambda n: n >= 123456)
    assert result == 123456
    assert calls == 120699


def test_negative_values_halve_toward_zero_with_exact_call_counts():
    assert shrink_int_with_stats(-20, lambda n: n <= -10) == (-10, 4)
    assert shrink_int_with_stats(-7, lambda n: n <= -3) == (-3, 4)
    assert shrink_int(-1, lambda n: True) == 0


def test_step_from_one_to_zero_is_tried_and_counted():
    assert shrink_int_with_stats(3, lambda n: n >= 1) == (1, 4)
    assert shrink_int_with_stats(1, lambda n: n >= 1) == (1, 3)


def test_chunk_removal_restarts_from_the_largest_size():
    assert shrink_list(list(range(1, 10)), lambda items: sum(items) >= 11) == [2, 9]
