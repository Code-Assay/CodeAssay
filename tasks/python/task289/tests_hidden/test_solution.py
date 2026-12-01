import pytest

from src.solution import join

L = [{"id": 1, "v": "a"}]
R = [{"id": 1, "v": "b"}, {"id": 2, "v": "c"}]


def test_worked_example_left_and_outer():
    assert join(L, R, "id", "left") == [{"id": 1, "v_l": "a", "v_r": "b"}]
    assert join(L, R, "id", "outer") == [
        {"id": 1, "v_l": "a", "v_r": "b"},
        {"id": 2, "v_l": None, "v_r": "c"},
    ]


def test_unknown_how_raises_value_error():
    with pytest.raises(ValueError):
        join(L, R, "id", "cross")


def test_right_join_keeps_unmatched_right_rows_after_matches():
    left = [{"id": 2, "a": 1}]
    right = [{"id": 1, "b": "p"}, {"id": 2, "b": "q"}]
    assert join(left, right, "id", "right") == [{"id": 2, "a": 1, "b": "q"}, {"id": 1, "a": None, "b": "p"}]


def test_rows_missing_the_key_never_match_but_are_kept_by_outer():
    left = [{"v": "no-key"}, {"id": 1, "v": "a"}]
    right = [{"id": 1, "v": "b"}, {"v": "orphan"}]
    assert join(left, right, "id") == [{"id": 1, "v_l": "a", "v_r": "b"}]
    assert join(left, right, "id", "outer") == [
        {"id": None, "v_l": "no-key", "v_r": None},
        {"id": 1, "v_l": "a", "v_r": "b"},
        {"id": None, "v_l": None, "v_r": "orphan"},
    ]


def test_custom_suffixes():
    assert join(L, R, "id", suffixes=("_left", "_right")) == [{"id": 1, "v_left": "a", "v_right": "b"}]


def test_inputs_are_not_mutated():
    left = [{"id": 1, "v": "a"}]
    right = [{"id": 1, "v": "b"}]
    join(left, right, "id", "outer")
    assert left == [{"id": 1, "v": "a"}] and right == [{"id": 1, "v": "b"}]


def test_unhashable_key_value_raises_type_error():
    with pytest.raises(TypeError):
        join([{"id": [1]}], [{"id": [1]}], "id")
