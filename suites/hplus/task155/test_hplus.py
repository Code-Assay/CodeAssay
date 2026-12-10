import pytest

from src.solution import group_by_aggregate


def test_rule03_count_is_an_int():
    """Rule 3: `'count'` (int"""
    records = [{"team": "red", "pts": 2.5}, {"team": "red", "pts": 1.5}, {"team": "blue", "pts": 3}]
    out = group_by_aggregate(records, "team", "pts")
    assert isinstance(out["red"]["count"], int)
    assert isinstance(out["blue"]["count"], int)


def test_rule06_sum_is_not_rounded():
    """Rule 6: the exact sum"""
    records = [
        {"g": "a", "x": 0.5},
        {"g": "a", "x": 0.25},
        {"g": "a", "x": 0.03125},
        {"g": "b", "x": 0.0009765625},
        {"g": "b", "x": 0.0009765625},
    ]
    out = group_by_aggregate(records, "g", "x")
    assert out["a"]["sum"] == 0.78125
    assert out["b"]["sum"] == 0.001953125


def test_rule09_sum_is_a_float_for_int_values():
    """Rule 9: Always return sums [...] as floats even when inputs are ints"""
    records = [{"team": "red", "pts": 3}, {"team": "red", "pts": 8}, {"team": "blue", "pts": 6}]
    out = group_by_aggregate(records, "team", "pts")
    assert isinstance(out["red"]["sum"], float)
    assert isinstance(out["blue"]["sum"], float)


def test_rule10_mean_is_a_float_for_int_values():
    """Rule 10: Always return [...] means as floats even when inputs are ints"""
    records = [{"team": "red", "pts": 3}, {"team": "red", "pts": 9}, {"team": "blue", "pts": 6}]
    out = group_by_aggregate(records, "team", "pts")
    assert isinstance(out["red"]["mean"], float)
    assert isinstance(out["blue"]["mean"], float)


def test_rule11_empty_records_return_empty_dict():
    """Rule 11: If `records` is empty, return an empty dict `{}`"""
    assert group_by_aggregate([], "team", "pts") == {}


def test_rule12_record_without_key_field_raises_key_error():
    """Rule 12: If any record is missing `key_field` [...] let the resulting KeyError propagate (do not catch it)"""
    with pytest.raises(KeyError):
        group_by_aggregate([{"pts": 4}], "team", "pts")
    with pytest.raises(KeyError):
        group_by_aggregate([{"team": "red", "pts": 4}, {"pts": 1}], "team", "pts")


def test_rule13_record_without_value_field_raises_key_error():
    """Rule 13: If any record is missing [...] `value_field`, let the resulting KeyError propagate (do not catch it)"""
    with pytest.raises(KeyError):
        group_by_aggregate([{"team": "red", "pts": 4}, {"team": "red"}], "team", "pts")
    with pytest.raises(KeyError):
        group_by_aggregate([{"team": "blue"}], "team", "pts")
