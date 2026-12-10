import pytest

from src.solution import knapsack


def test_rule09_negative_weight_raises_value_error():
    """Rule 9: a negative weight"""
    with pytest.raises(ValueError):
        knapsack([("p", 2, 3), ("q", -4, 6)], 10)
    with pytest.raises(ValueError):
        knapsack([("solo", -2, 5)], 0)


def test_rule10_negative_value_raises_value_error():
    """Rule 10: a negative value"""
    with pytest.raises(ValueError):
        knapsack([("p", 2, 3), ("q", 1, -6)], 4)
    with pytest.raises(ValueError):
        knapsack([("only", 0, -1)], 3)


def test_rule11_duplicate_name_raises_value_error():
    """Rule 11: a duplicate name"""
    with pytest.raises(ValueError):
        knapsack([("k", 1, 1), ("m", 2, 5), ("k", 3, 4)], 9)
    with pytest.raises(ValueError):
        knapsack([("x", 1, 1), ("x", 1, 1)], 1)


def test_rule12_item_that_is_not_a_str_int_int_triple_raises_value_error():
    """Rule 12: or an item that is not a (str, int, int) triple"""
    with pytest.raises(ValueError):
        knapsack([(7, 2, 3)], 5)
    with pytest.raises(ValueError):
        knapsack([("ok", 1, 1), (None, 2, 2)], 5)
    with pytest.raises(ValueError):
        knapsack([("w", 1.5, 2)], 5)
    with pytest.raises(ValueError):
        knapsack([("a", 1, 1, 1)], 5)


def test_rule13_bool_weight_or_value_raises_value_error():
    """Rule 13: with non-bool ints"""
    with pytest.raises(ValueError):
        knapsack([("a", 2, True)], 5)
    with pytest.raises(ValueError):
        knapsack([("b", False, 3)], 5)


def test_rule14_empty_items_list():
    """Rule 14: An empty items list returns (0, [])"""
    assert knapsack([], 0) == (0, [])
    assert knapsack([], 3) == (0, [])
