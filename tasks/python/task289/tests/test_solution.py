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


def test_inner_keeps_only_matches_and_non_shared_names():
    left = [{"id": 1, "name": "x"}, {"id": 3, "name": "z"}]
    right = [{"id": 1, "score": 9}]
    assert join(left, right, "id") == [{"id": 1, "name": "x", "score": 9}]


def test_unknown_how_raises_value_error():
    with pytest.raises(ValueError):
        join(L, R, "id", "cross")


def test_repeated_keys_produce_all_pairs_in_order():
    left = [{"id": 1, "a": 1}, {"id": 1, "a": 2}]
    right = [{"id": 1, "b": "p"}, {"id": 1, "b": "q"}]
    assert [(r["a"], r["b"]) for r in join(left, right, "id")] == [(1, "p"), (1, "q"), (2, "p"), (2, "q")]


def test_right_join_keeps_unmatched_right_rows_after_matches():
    left = [{"id": 2, "a": 1}]
    right = [{"id": 1, "b": "p"}, {"id": 2, "b": "q"}]
    assert join(left, right, "id", "right") == [{"id": 2, "a": 1, "b": "q"}, {"id": 1, "a": None, "b": "p"}]


def test_equal_suffixes_and_non_dict_rows_raise():
    with pytest.raises(ValueError):
        join(L, R, "id", suffixes=("_x", "_x"))
    with pytest.raises(TypeError):
        join([("id", 1)], R, "id")


def test_rows_missing_the_key_never_match_but_are_kept_by_outer():
    left = [{"v": "no-key"}, {"id": 1, "v": "a"}]
    right = [{"id": 1, "v": "b"}, {"v": "orphan"}]
    assert join(left, right, "id") == [{"id": 1, "v_l": "a", "v_r": "b"}]
    assert join(left, right, "id", "outer") == [
        {"id": None, "v_l": "no-key", "v_r": None},
        {"id": 1, "v_l": "a", "v_r": "b"},
        {"id": None, "v_l": None, "v_r": "orphan"},
    ]


def test_empty_inputs():
    assert join([], R, "id") == []
    assert join([], R, "id", "right") == [{"id": 1, "v": "b"}, {"id": 2, "v": "c"}]
    assert join(L, [], "id", "left") == [{"id": 1, "v": "a"}]


def test_custom_suffixes():
    assert join(L, R, "id", suffixes=("_left", "_right")) == [{"id": 1, "v_left": "a", "v_right": "b"}]


def test_left_row_without_match_has_none_for_right_only_fields():
    left = [{"id": 5, "a": 1}]
    right = [{"id": 6, "b": 2, "c": 3}]
    assert join(left, right, "id", "left") == [{"id": 5, "a": 1, "b": None, "c": None}]


def test_inputs_are_not_mutated():
    left = [{"id": 1, "v": "a"}]
    right = [{"id": 1, "v": "b"}]
    join(left, right, "id", "outer")
    assert left == [{"id": 1, "v": "a"}] and right == [{"id": 1, "v": "b"}]


def test_key_values_of_different_types_do_not_match():
    assert join([{"id": 1}], [{"id": "1"}], "id") == []


def test_unhashable_key_value_raises_type_error():
    with pytest.raises(TypeError):
        join([{"id": [1]}], [{"id": [1]}], "id")


def test_heterogeneous_rows_share_the_union_schema():
    left = [{"id": 1, "a": 1}, {"id": 2, "b": 2}]
    right = [{"id": 1, "c": 3}, {"id": 3, "a": 9}]
    assert join(left, right, "id") == [{"id": 1, "a_l": 1, "b": None, "c": 3, "a_r": None}]
    assert join(left, right, "id", "outer") == [
        {"id": 1, "a_l": 1, "b": None, "c": 3, "a_r": None},
        {"id": 2, "a_l": None, "b": 2, "c": None, "a_r": None},
        {"id": 3, "a_l": None, "b": None, "c": None, "a_r": 9},
    ]
    assert list(join(left, right, "id")[0]) == ["id", "a_l", "b", "c", "a_r"]
