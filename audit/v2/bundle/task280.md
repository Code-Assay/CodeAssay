# task280: Pivot Table

## Description

Implement pivot(rows: list[dict], index: str, columns: str, values: str, aggfunc: str = 'sum', fill=None) -> dict and to_table(pivoted: dict) -> list[list]. pivot first checks aggfunc, which must be one of 'sum', 'count', 'mean', 'min', or 'max', and raises ValueError otherwise. A record that lacks the index field or the columns field is skipped entirely. Every record that has both fields contributes its index value to the set of row keys and its columns value to the set of column keys, even when it lacks the values field. A record that lacks the values field is still counted by 'count' but is skipped by the four other functions. For 'sum', 'mean', 'min', and 'max' every value that is used must be an int or a float, and a bool or any other type raises TypeError; 'count' never inspects the values. The result maps each row key, in sorted order, to a dict that maps every column key, in sorted order, to the aggregate of the records in that cell: 'sum' is the sum, 'count' is the number of records, 'mean' is the sum divided by the number of records as a float, 'min' and 'max' are the smallest and largest value. A cell with no contributing record holds fill. An empty rows list returns {}. to_table(pivoted) returns a header row ['index'] followed by the sorted column keys, then one row per row key in the same order as pivoted holding the row key followed by its cell values in column order; to_table({}) returns [['index']]. Worked example: rows = [{'r': 'a', 'c': 'x', 'v': 1}, {'r': 'a', 'c': 'y', 'v': 2}, {'r': 'b', 'c': 'x', 'v': 3}, {'r': 'a', 'c': 'x', 'v': 4}]; pivot(rows, 'r', 'c', 'v') returns {'a': {'x': 5, 'y': 2}, 'b': {'x': 3, 'y': None}} and to_table of that result returns [['index', 'x', 'y'], ['a', 5, 2], ['b', 3, None]].

## Reference solution (src/solution.py)

```python
from typing import Any

_FUNCS = ("sum", "count", "mean", "min", "max")


def _aggregate(aggfunc: str, cell: list) -> Any:
    if aggfunc == "sum":
        return sum(cell)
    if aggfunc == "count":
        return len(cell)
    if aggfunc == "mean":
        return sum(cell) / len(cell)
    if aggfunc == "min":
        return min(cell)
    return max(cell)


def pivot(rows: list[dict], index: str, columns: str, values: str,
          aggfunc: str = "sum", fill=None) -> dict[str, dict[str, Any]]:
    """Group rows by index and columns fields and aggregate the values field."""
    if aggfunc not in _FUNCS:
        raise ValueError(f"unknown aggfunc {aggfunc!r}")
    cells: dict[tuple, list] = {}
    row_keys: set = set()
    col_keys: set = set()
    for record in rows:
        if index not in record or columns not in record:
            continue
        key = (record[index], record[columns])
        row_keys.add(key[0])
        col_keys.add(key[1])
        cell = cells.setdefault(key, [])
        if aggfunc == "count":
            cell.append(1)
        elif values in record:
            value = record[values]
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError("values must be int or float for numeric aggfunc")
            cell.append(value)
    result: dict = {}
    for r in sorted(row_keys):
        result[r] = {}
        for c in sorted(col_keys):
            cell = cells.get((r, c), [])
            result[r][c] = _aggregate(aggfunc, cell) if cell else fill
    return result


def to_table(pivoted: dict[str, dict[str, Any]]) -> list[list]:
    """Render a pivot result as a header row plus one row per index key."""
    cols: list = sorted({c for inner in pivoted.values() for c in inner})
    table: list[list] = [["index", *cols]]
    for r, inner in pivoted.items():
        table.append([r, *[inner.get(c) for c in cols]])
    return table
```

## Full test suite (tests/test_solution.py)

```python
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
```
