import pytest

from src.solution import shrink_int, shrink_int_with_stats, shrink_list


def test_rule01_fails_that_is_not_callable_raises_type_error():
    """Rule 1: fails must be callable (TypeError otherwise)"""
    with pytest.raises(TypeError):
        shrink_int(6, 12)
    with pytest.raises(TypeError):
        shrink_int_with_stats(6, None)
    with pytest.raises(TypeError):
        shrink_list([1, 2], "abc")


def test_rule02_value_that_is_not_an_int_raises_type_error():
    """Rule 2: value must be an int [...] (TypeError otherwise)"""
    with pytest.raises(TypeError):
        shrink_int(4.0, lambda n: True)
    with pytest.raises(TypeError):
        shrink_int_with_stats(7.5, lambda n: True)
    with pytest.raises(TypeError):
        shrink_int("8", lambda n: True)


def test_rule03_bool_value_raises_type_error():
    """Rule 3: that is not a bool"""
    with pytest.raises(TypeError):
        shrink_int(False, lambda n: True)
    with pytest.raises(TypeError):
        shrink_int_with_stats(True, lambda n: True)


def test_rule06_negative_value_is_halved_toward_zero():
    """Rule 6: or -((-current) // 2) when negative"""
    assert shrink_int_with_stats(-9, lambda n: n <= -4) == (-4, 4)
    assert shrink_int(-9, lambda n: n in (-9, -4)) == -4


def test_rule07_fails_is_not_called_again_once_zero_is_reached():
    """Rule 7: is different from current

    Rule 9: while current is not zero
    """
    for value, expected in ((0, [0]), (2, [2, 1, 0]), (5, [5, 2, 1, 0]), (-3, [-3, -1, 0])):
        seen = []

        def always(n):
            seen.append(n)
            if len(seen) > 40:
                raise AssertionError("fails was called more than 40 times")
            return True

        assert shrink_int(value, always) == 0
        assert seen == expected


def test_rule10_negative_value_steps_up_toward_zero():
    """Rule 10: current + 1 for negative"""
    assert shrink_int(-50, lambda n: n <= -20) == -20
    assert shrink_int_with_stats(-6, lambda n: n <= -2) == (-2, 5)


def test_rule13_list_that_does_not_fail_raises_value_error():
    """Rule 13: shrink_list requires fails(items) to be True (ValueError otherwise)"""
    with pytest.raises(ValueError):
        shrink_list([], lambda xs: False)
    with pytest.raises(ValueError):
        shrink_list(["a", "b"], lambda xs: False)
    with pytest.raises(ValueError):
        shrink_list([4, 5], lambda xs: len(xs) == 1)


def test_rule14_result_is_not_the_given_list():
    """Rule 14: returns a new list"""
    items = [10, 20]
    assert shrink_list(items, lambda xs: len(xs) == 2 and sum(xs) >= 5) is not items
    letters = ["a", "b"]
    assert shrink_list(letters, lambda xs: len(xs) == 2) is not letters
    empty = []
    assert shrink_list(empty, lambda xs: True) is not empty


def test_rule15_first_chunk_size_is_half_the_length():
    """Rule 15: for chunk sizes starting at len(current) // 2"""
    assert shrink_list(["p", "q", "r"], lambda xs: len(xs) != 1) == ["q", "r"]
    assert shrink_list(list("wxyz"), lambda xs: len(xs) % 2 == 0) == ["y", "z"]


def test_rule16_chunk_size_three_is_followed_by_one():
    """Rule 16: and halving"""
    assert shrink_list(list("abcdef"), lambda xs: "e" in xs and "f" in xs and len(xs) % 2 == 0) == list("abcdef")
    assert shrink_list(list("abcdefg"), lambda xs: "g" in xs and len(xs) in (7, 5)) == list("abcdefg")


def test_rule18_first_removable_chunk_from_the_left_is_removed():
    """Rule 18: scanning start positions from 0"""
    assert shrink_list(["x", "y", "z"], lambda xs: len(xs) >= 2) == ["y", "z"]
    assert shrink_list(list("pqrs"), lambda xs: len(xs) >= 2) == ["r", "s"]


def test_rule19_chunks_start_at_multiples_of_the_chunk_size():
    """Rule 19: in steps of the chunk size"""
    assert shrink_list(list("abcd"), lambda xs: "a" in xs and "d" in xs and len(xs) % 2 == 0) == list("abcd")
    assert shrink_list(list("abcdef"), lambda xs: "a" in xs and "f" in xs and len(xs) % 3 == 0) == list("abcdef")


def test_rule21_larger_chunk_is_tried_again_after_a_removal():
    """Rule 21: and then restarting from the largest chunk size again"""
    failing = (list("abcde"), list("bcde"), list("de"))
    assert shrink_list(list("abcde"), lambda xs: xs in failing) == ["d", "e"]


def test_rule25_bool_elements_are_left_as_they_are():
    """Rule 25: (not bool)"""
    result = shrink_list([False, True, 4], lambda xs: len(xs) == 3)
    assert result == [False, True, 0]
    assert result[0] is False and result[1] is True
    pair = shrink_list([True, True], lambda xs: len(xs) == 2)
    assert pair == [True, True]
    assert pair[0] is True and pair[1] is True
