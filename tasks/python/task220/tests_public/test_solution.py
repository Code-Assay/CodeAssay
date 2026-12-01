import pytest

from src.solution import assert_same, diff_paths


def test_equal_and_simple_scalar_difference():
    assert diff_paths({"a": [1, "x", None]}, {"a": [1, "x", None]}) == []
    assert diff_paths(1, 2) == ["root: expected 1 got 2"]
    assert diff_paths({"a": "x"}, {"a": "y"}) == ["root.a: expected 'x' got 'y'"]


def test_float_tolerance_boundaries():
    assert diff_paths(0.0, 1e-9) == []
    assert diff_paths(0.0, 1e-10) == []
    assert diff_paths(0.0, 2e-9) == ["root: expected 0.0 got 2e-09"]
    assert diff_paths(1, 1.0) == []
    assert diff_paths([0.5], [0.5 + 1e-8]) == ["root[0]: expected 0.5 got 0.50000001"]


def test_assert_same_raises_with_joined_message():
    with pytest.raises(AssertionError) as info:
        assert_same({"a": 1, "b": 2}, {"a": 2})
    assert str(info.value) == "root: missing key b\nroot.a: expected 1 got 2"
    assert assert_same({"a": 1}, {"a": 1}) is None


def test_nested_paths_through_lists_and_dicts():
    expected = {"items": [{"name": "a"}, {"name": "b"}, {"name": "c"}]}
    actual = {"items": [{"name": "a"}, {"name": "b"}, {"name": "x"}]}
    assert diff_paths(expected, actual) == ["root.items[2].name: expected 'c' got 'x'"]


def test_missing_then_unexpected_keys_sorted_then_shared_keys():
    expected = {"z": 1, "b": 1, "a": 1, "m": 1}
    actual = {"y": 1, "c": 1, "a": 2, "m": 3}
    assert diff_paths(expected, actual) == [
        "root: missing key b",
        "root: missing key z",
        "root: unexpected key c",
        "root: unexpected key y",
        "root.a: expected 1 got 2",
        "root.m: expected 1 got 3",
    ]


def test_none_versus_value():
    assert diff_paths({"a": None}, {"a": 0}) == ["root.a: expected None got 0"]
    assert diff_paths([None], ["x"]) == ["root[0]: expected None got 'x'"]


def test_nan_is_never_within_tolerance():
    nan = float("nan")
    assert diff_paths(nan, 1) == ["root: expected nan got 1"]
    assert diff_paths([1.0], [nan]) == ["root[0]: expected 1.0 got nan"]
    assert diff_paths({"a": nan}, {"a": nan}) == ["root.a: expected nan got nan"]
