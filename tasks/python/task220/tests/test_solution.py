import pytest

from src.solution import assert_same, diff_paths


def test_example_from_description():
    expected = {"name": "a", "items": [1, 2, 3], "meta": {"k": 1}}
    actual = {"name": "b", "items": [1, 5], "extra": 0}
    assert diff_paths(expected, actual) == [
        "root: missing key meta",
        "root: unexpected key extra",
        "root.items: length 3 != 2",
        "root.items[1]: expected 2 got 5",
        "root.name: expected 'a' got 'b'",
    ]


def test_equal_and_simple_scalar_difference():
    assert diff_paths({"a": [1, "x", None]}, {"a": [1, "x", None]}) == []
    assert diff_paths(1, 2) == ["root: expected 1 got 2"]
    assert diff_paths({"a": "x"}, {"a": "y"}) == ["root.a: expected 'x' got 'y'"]


def test_empty_containers_and_none_are_equal():
    assert diff_paths({}, {}) == []
    assert diff_paths([], []) == []
    assert diff_paths(None, None) == []
    assert diff_paths("", "") == []


def test_float_tolerance_boundaries():
    assert diff_paths(0.0, 1e-9) == []
    assert diff_paths(0.0, 1e-10) == []
    assert diff_paths(0.0, 2e-9) == ["root: expected 0.0 got 2e-09"]
    assert diff_paths(1, 1.0) == []
    assert diff_paths([0.5], [0.5 + 1e-8]) == ["root[0]: expected 0.5 got 0.50000001"]


def test_type_mismatch_reported_without_descending():
    assert diff_paths({"a": 1}, [1]) == ["root: expected {'a': 1} got [1]"]
    assert diff_paths(True, 1) == ["root: expected True got 1"]
    assert diff_paths(1, "1") == ["root: expected 1 got '1'"]
    assert diff_paths({"k": [1, 2]}, {"k": {"x": 1}}) == ["root.k: expected [1, 2] got {'x': 1}"]


def test_assert_same_raises_with_joined_message():
    with pytest.raises(AssertionError) as info:
        assert_same({"a": 1, "b": 2}, {"a": 2})
    assert str(info.value) == "root: missing key b\nroot.a: expected 1 got 2"
    assert assert_same({"a": 1}, {"a": 1}) is None


def test_assert_same_raises_for_list_difference():
    with pytest.raises(AssertionError) as info:
        assert_same([1, 2], [1, 3, 4])
    assert str(info.value) == "root: length 2 != 3\nroot[1]: expected 2 got 3"


def test_nested_paths_through_lists_and_dicts():
    expected = {"items": [{"name": "a"}, {"name": "b"}, {"name": "c"}]}
    actual = {"items": [{"name": "a"}, {"name": "b"}, {"name": "x"}]}
    assert diff_paths(expected, actual) == ["root.items[2].name: expected 'c' got 'x'"]


def test_list_length_then_common_prefix():
    assert diff_paths([1, 2, 3], [1, 9]) == [
        "root: length 3 != 2",
        "root[1]: expected 2 got 9",
    ]
    assert diff_paths([1], [1, 2, 3]) == ["root: length 1 != 3"]
    assert diff_paths([1, 2], [1, 2]) == []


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


def test_depth_first_order_parent_before_children_before_later_siblings():
    expected = {"a": {"x": [1, 2], "y": 1}, "b": 2, "c": 3}
    actual = {"a": {"x": [1], "y": 9}, "b": 5, "c": 3}
    assert diff_paths(expected, actual) == [
        "root.a.x: length 2 != 1",
        "root.a.y: expected 1 got 9",
        "root.b: expected 2 got 5",
    ]


def test_none_versus_value():
    assert diff_paths({"a": None}, {"a": 0}) == ["root.a: expected None got 0"]
    assert diff_paths([None], ["x"]) == ["root[0]: expected None got 'x'"]


def test_non_string_keys_use_str_form():
    assert diff_paths({1: "a", 2: "b"}, {1: "a"}) == ["root: missing key 2"]
    assert diff_paths({10: "a", 9: "b"}, {10: "x", 9: "y"}) == [
        "root.10: expected 'a' got 'x'",
        "root.9: expected 'b' got 'y'",
    ]


def test_nan_is_never_within_tolerance():
    nan = float("nan")
    assert diff_paths(nan, 1) == ["root: expected nan got 1"]
    assert diff_paths([1.0], [nan]) == ["root[0]: expected 1.0 got nan"]
    assert diff_paths({"a": nan}, {"a": nan}) == ["root.a: expected nan got nan"]
