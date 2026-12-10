from src.solution import assert_same, diff_paths


def test_rule07_int_and_float_are_compared_as_numbers():
    """Rule 7: if both are numbers (int or float"""
    assert diff_paths(2, 2.0) == []
    assert diff_paths([3.0, 4], [3, 4.0]) == []
    assert diff_paths({"n": 7}, {"n": 7.0}) == []


def test_rule09_numbers_within_the_tolerance_are_equal():
    """Rule 9: they are equal when abs(e - a) <= 1e-9"""
    assert diff_paths(3.0, 3.0 + 4e-10) == []
    assert diff_paths(-1e-9, 0.0) == []
    assert diff_paths({"x": [1e-9, 2]}, {"x": [2e-9, 2]}) == []
    assert len(diff_paths(0.0, 1.5e-9)) == 1
    assert len(diff_paths(1000000.0, 1000000.0005)) == 1


def test_rule17_missing_and_unexpected_keys_are_each_sorted():
    """Rule 17: each group sorted"""
    expected = {"q": 1, "d": 1, "k": 1}
    actual = {"w": 1, "c": 1, "p": 1}
    assert diff_paths(expected, actual) == [
        "root: missing key d",
        "root: missing key k",
        "root: missing key q",
        "root: unexpected key c",
        "root: unexpected key p",
        "root: unexpected key w",
    ]
    assert diff_paths([{"b": 0, "a": 0}], [{}]) == ["root[0]: missing key a", "root[0]: missing key b"]


def test_rule18_groups_are_sorted_by_the_string_form_of_the_keys():
    """Rule 18: by str(key)"""
    assert diff_paths({10: 0, 9: 0, 100: 0}, {}) == [
        "root: missing key 10",
        "root: missing key 100",
        "root: missing key 9",
    ]
    assert diff_paths({}, {2: 0, 11: 0}) == ["root: unexpected key 11", "root: unexpected key 2"]
    assert diff_paths({"b": 0, 1: 0}, {}) == ["root: missing key 1", "root: missing key b"]


def test_rule29_assert_same_returns_none_for_equal_values():
    """Rule 29: returns None when diff_paths gives []"""
    assert assert_same([1, {"k": "v"}], [1, {"k": "v"}]) is None
    assert assert_same("same", "same") is None
    assert assert_same({}, {}) is None
