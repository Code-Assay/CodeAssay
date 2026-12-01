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


def test_empty_containers_and_none_are_equal():
    assert diff_paths({}, {}) == []
    assert diff_paths([], []) == []
    assert diff_paths(None, None) == []
    assert diff_paths("", "") == []


def test_type_mismatch_reported_without_descending():
    assert diff_paths({"a": 1}, [1]) == ["root: expected {'a': 1} got [1]"]
    assert diff_paths(True, 1) == ["root: expected True got 1"]
    assert diff_paths(1, "1") == ["root: expected 1 got '1'"]
    assert diff_paths({"k": [1, 2]}, {"k": {"x": 1}}) == ["root.k: expected [1, 2] got {'x': 1}"]


def test_assert_same_raises_for_list_difference():
    with pytest.raises(AssertionError) as info:
        assert_same([1, 2], [1, 3, 4])
    assert str(info.value) == "root: length 2 != 3\nroot[1]: expected 2 got 3"


def test_list_length_then_common_prefix():
    assert diff_paths([1, 2, 3], [1, 9]) == [
        "root: length 3 != 2",
        "root[1]: expected 2 got 9",
    ]
    assert diff_paths([1], [1, 2, 3]) == ["root: length 1 != 3"]
    assert diff_paths([1, 2], [1, 2]) == []


def test_depth_first_order_parent_before_children_before_later_siblings():
    expected = {"a": {"x": [1, 2], "y": 1}, "b": 2, "c": 3}
    actual = {"a": {"x": [1], "y": 9}, "b": 5, "c": 3}
    assert diff_paths(expected, actual) == [
        "root.a.x: length 2 != 1",
        "root.a.y: expected 1 got 9",
        "root.b: expected 2 got 5",
    ]


def test_non_string_keys_use_str_form():
    assert diff_paths({1: "a", 2: "b"}, {1: "a"}) == ["root: missing key 2"]
    assert diff_paths({10: "a", 9: "b"}, {10: "x", 9: "y"}) == [
        "root.10: expected 'a' got 'x'",
        "root.9: expected 'b' got 'y'",
    ]
