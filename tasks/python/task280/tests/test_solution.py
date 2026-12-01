import pytest

from src.solution import pivot, to_table

ROWS = [
    {"r": "a", "c": "x", "v": 1},
    {"r": "a", "c": "y", "v": 2},
    {"r": "b", "c": "x", "v": 3},
    {"r": "a", "c": "x", "v": 4},
]


def test_worked_example_from_description():
    result = pivot(ROWS, "r", "c", "v")
    assert result == {"a": {"x": 5, "y": 2}, "b": {"x": 3, "y": None}}
    assert to_table(result) == [["index", "x", "y"], ["a", 5, 2], ["b", 3, None]]


def test_count_includes_records_missing_values_but_sum_skips_them():
    rows = ROWS + [{"r": "b", "c": "y"}]
    assert pivot(rows, "r", "c", "v", "count") == {"a": {"x": 2, "y": 1}, "b": {"x": 1, "y": 1}}
    assert pivot(rows, "r", "c", "v", "sum") == {"a": {"x": 5, "y": 2}, "b": {"x": 3, "y": None}}


def test_empty_rows():
    assert pivot([], "r", "c", "v") == {}
    assert to_table({}) == [["index"]]


def test_single_record():
    assert pivot([{"r": "a", "c": "x", "v": 7}], "r", "c", "v", "mean") == {"a": {"x": 7.0}}
    assert to_table({"a": {"x": 7.0}}) == [["index", "x"], ["a", 7.0]]


def test_unknown_aggfunc_raises_value_error():
    with pytest.raises(ValueError):
        pivot(ROWS, "r", "c", "v", "median")
    with pytest.raises(ValueError):
        pivot([], "r", "c", "v", "SUM")


def test_non_numeric_value_with_sum_raises_type_error():
    rows = [{"r": "a", "c": "x", "v": "1"}]
    with pytest.raises(TypeError):
        pivot(rows, "r", "c", "v")
    with pytest.raises(TypeError):
        pivot([{"r": "a", "c": "x", "v": None}], "r", "c", "v", "max")


def test_mean_min_and_max():
    assert pivot(ROWS, "r", "c", "v", "mean") == {"a": {"x": 2.5, "y": 2.0}, "b": {"x": 3.0, "y": None}}
    assert pivot(ROWS, "r", "c", "v", "min") == {"a": {"x": 1, "y": 2}, "b": {"x": 3, "y": None}}
    assert pivot(ROWS, "r", "c", "v", "max") == {"a": {"x": 4, "y": 2}, "b": {"x": 3, "y": None}}


def test_records_missing_index_or_columns_are_skipped_entirely():
    rows = ROWS + [{"c": "z", "v": 100}, {"r": "q", "v": 100}]
    assert pivot(rows, "r", "c", "v", "count") == {"a": {"x": 2, "y": 1}, "b": {"x": 1, "y": None}}


def test_fill_used_for_empty_cells_only():
    result = pivot(ROWS, "r", "c", "v", fill=0)
    assert result == {"a": {"x": 5, "y": 2}, "b": {"x": 3, "y": 0}}
    rows = [{"r": "a", "c": "x"}, {"r": "b", "c": "x", "v": 1}]
    assert pivot(rows, "r", "c", "v", "sum", fill=-1) == {"a": {"x": -1}, "b": {"x": 1}}


def test_count_ignores_value_types_but_mean_rejects_them():
    rows = [{"r": "a", "c": "x", "v": "text"}, {"r": "a", "c": "x", "v": [1]}]
    assert pivot(rows, "r", "c", "v", "count") == {"a": {"x": 2}}
    with pytest.raises(TypeError):
        pivot(rows, "r", "c", "v", "mean")


def test_keys_sorted_and_table_follows_that_order():
    rows = [
        {"r": "z", "c": "b", "v": 1},
        {"r": "m", "c": "a", "v": 2},
        {"r": "a", "c": "c", "v": 3},
    ]
    result = pivot(rows, "r", "c", "v")
    assert list(result) == ["a", "m", "z"]
    assert all(list(inner) == ["a", "b", "c"] for inner in result.values())
    assert to_table(result) == [
        ["index", "a", "b", "c"],
        ["a", None, None, 3],
        ["m", 2, None, None],
        ["z", None, 1, None],
    ]


def test_bool_value_with_numeric_aggfunc_raises_type_error():
    rows = [{"r": "a", "c": "x", "v": True}]
    with pytest.raises(TypeError):
        pivot(rows, "r", "c", "v", "sum")
    with pytest.raises(TypeError):
        pivot(rows, "r", "c", "v", "min")
    assert pivot(rows, "r", "c", "v", "count") == {"a": {"x": 1}}


def test_records_missing_fields_before_valid_ones_are_skipped_and_counts_are_exact():
    rows = [{"v": 1}, {"r": "east", "c": "q1", "v": 10}, {"r": "east", "c": "q1", "v": 5}, {"r": "west", "c": "q1"}]
    assert pivot(rows, "r", "c", "v", "count") == {"east": {"q1": 2}, "west": {"q1": 1}}
    assert pivot(rows, "r", "c", "v", "sum", fill=0) == {"east": {"q1": 15}, "west": {"q1": 0}}
