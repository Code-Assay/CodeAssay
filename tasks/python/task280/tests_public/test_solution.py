import pytest

from src.solution import pivot, to_table

ROWS = [
    {"r": "a", "c": "x", "v": 1},
    {"r": "a", "c": "y", "v": 2},
    {"r": "b", "c": "x", "v": 3},
    {"r": "a", "c": "x", "v": 4},
]


def test_count_includes_records_missing_values_but_sum_skips_them():
    rows = ROWS + [{"r": "b", "c": "y"}]
    assert pivot(rows, "r", "c", "v", "count") == {"a": {"x": 2, "y": 1}, "b": {"x": 1, "y": 1}}
    assert pivot(rows, "r", "c", "v", "sum") == {"a": {"x": 5, "y": 2}, "b": {"x": 3, "y": None}}


def test_single_record():
    assert pivot([{"r": "a", "c": "x", "v": 7}], "r", "c", "v", "mean") == {"a": {"x": 7.0}}
    assert to_table({"a": {"x": 7.0}}) == [["index", "x"], ["a", 7.0]]


def test_non_numeric_value_with_sum_raises_type_error():
    rows = [{"r": "a", "c": "x", "v": "1"}]
    with pytest.raises(TypeError):
        pivot(rows, "r", "c", "v")
    with pytest.raises(TypeError):
        pivot([{"r": "a", "c": "x", "v": None}], "r", "c", "v", "max")


def test_records_missing_index_or_columns_are_skipped_entirely():
    rows = ROWS + [{"c": "z", "v": 100}, {"r": "q", "v": 100}]
    assert pivot(rows, "r", "c", "v", "count") == {"a": {"x": 2, "y": 1}, "b": {"x": 1, "y": None}}


def test_count_ignores_value_types_but_mean_rejects_them():
    rows = [{"r": "a", "c": "x", "v": "text"}, {"r": "a", "c": "x", "v": [1]}]
    assert pivot(rows, "r", "c", "v", "count") == {"a": {"x": 2}}
    with pytest.raises(TypeError):
        pivot(rows, "r", "c", "v", "mean")


def test_bool_value_with_numeric_aggfunc_raises_type_error():
    rows = [{"r": "a", "c": "x", "v": True}]
    with pytest.raises(TypeError):
        pivot(rows, "r", "c", "v", "sum")
    with pytest.raises(TypeError):
        pivot(rows, "r", "c", "v", "min")
    assert pivot(rows, "r", "c", "v", "count") == {"a": {"x": 1}}
