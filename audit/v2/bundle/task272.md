# task272: CSV Schema Inference

## Description

infer_schema(path: str, sample_rows: int | None = None, null_values: tuple[str, ...] = ('', 'NA', 'null')) -> dict[str, dict] reads the UTF-8 CSV file at path with csv.reader (opened with newline='') and returns, for each header name in header order, a dict {'type': t, 'nulls': n, 'unique': u}. sample_rows < 1 raises ValueError; None means every row. A file with no header row raises ValueError (an empty file, and a file whose first line is blank, both count as having no header), and a header with a repeated name raises ValueError. Rows after the header are examined in order; a row with no cells at all (a blank line) is skipped and not counted; otherwise the first sample_rows counted rows are examined. In an examined row the cell for column i is null when the row has fewer than i + 1 cells or when the cell string is exactly one of null_values; cells beyond the header length are ignored. nulls is the number of null cells and unique is the number of distinct non-null cell strings, compared exactly. The type is chosen over the non-null cell strings of the column in this order of preference, and it is 'str' when there are no non-null cells: 'int' when every value fully matches [+-]?[0-9]+; else 'float' when every value fully matches [+-]?([0-9]+\.[0-9]*|\.[0-9]+|[0-9]+)([eE][+-]?[0-9]+)?, so 'inf', 'nan' and '1_000' are not floats; else 'bool' when every value lowercased is one of true, false, yes, no; else 'date' when every value matches [0-9]{4}-[0-9]{2}-[0-9]{2} and datetime.date.fromisoformat accepts it; else 'str'. Values are not stripped of whitespace. Example: for a file holding the lines 'id,price,active,when,name', '1,1.5,true,2024-01-02,ann' and '2,NA,no,2024-02-03,', infer_schema(path) returns {'id': {'type': 'int', 'nulls': 0, 'unique': 2}, 'price': {'type': 'float', 'nulls': 1, 'unique': 1}, 'active': {'type': 'bool', 'nulls': 0, 'unique': 2}, 'when': {'type': 'date', 'nulls': 0, 'unique': 2}, 'name': {'type': 'str', 'nulls': 1, 'unique': 1}}.

## Reference solution (src/solution.py)

```python
import csv
import datetime
import re

_INT = re.compile(r"[+-]?[0-9]+")
_FLOAT = re.compile(r"[+-]?([0-9]+\.[0-9]*|\.[0-9]+|[0-9]+)([eE][+-]?[0-9]+)?")
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_BOOLS = {"true", "false", "yes", "no"}


def _is_date(value: str) -> bool:
    if not _DATE.fullmatch(value):
        return False
    try:
        datetime.date.fromisoformat(value)
    except ValueError:
        return False
    return True


_CHECKS = [
    ("int", lambda v: _INT.fullmatch(v) is not None),
    ("float", lambda v: _FLOAT.fullmatch(v) is not None),
    ("bool", lambda v: v.lower() in _BOOLS),
    ("date", _is_date),
]


def _infer_type(values: list[str]) -> str:
    if not values:
        return "str"
    for name, check in _CHECKS:
        if all(check(v) for v in values):
            return name
    return "str"


def infer_schema(path, sample_rows=None, null_values=("", "NA", "null")):
    if sample_rows is not None and sample_rows < 1:
        raise ValueError("sample_rows must be at least 1")
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        header = next(reader, None)
        if not header:
            raise ValueError("file has no header row")
        if len(set(header)) != len(header):
            raise ValueError("duplicate header names")
        values = [[] for _ in header]
        nulls = [0] * len(header)
        examined = 0
        for row in reader:
            if not row:
                continue
            if sample_rows is not None and examined >= sample_rows:
                break
            examined += 1
            for i in range(len(header)):
                if i >= len(row) or row[i] in null_values:
                    nulls[i] += 1
                else:
                    values[i].append(row[i])
    return {
        name: {"type": _infer_type(values[i]), "nulls": nulls[i], "unique": len(set(values[i]))}
        for i, name in enumerate(header)
    }
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import infer_schema


def csv_file(tmp_path, *lines):
    p = tmp_path / "data.csv"
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(p)


def col(t, nulls, unique):
    return {"type": t, "nulls": nulls, "unique": unique}


def test_example_from_description(tmp_path):
    p = csv_file(tmp_path, "id,price,active,when,name", "1,1.5,true,2024-01-02,ann", "2,NA,no,2024-02-03,")
    assert infer_schema(p) == {
        "id": col("int", 0, 2),
        "price": col("float", 1, 1),
        "active": col("bool", 0, 2),
        "when": col("date", 0, 2),
        "name": col("str", 1, 1),
    }


def test_int_float_and_str_columns(tmp_path):
    p = csv_file(tmp_path, "a,b,c", "1,2.0,x", "-2,3,y", "+3,-4.5,x")
    assert infer_schema(p) == {"a": col("int", 0, 3), "b": col("float", 0, 3), "c": col("str", 0, 2)}


def test_header_only_gives_str_columns(tmp_path):
    p = csv_file(tmp_path, "a,b")
    assert infer_schema(p) == {"a": col("str", 0, 0), "b": col("str", 0, 0)}


def test_empty_file_raises(tmp_path):
    p = tmp_path / "empty.csv"
    p.write_bytes(b"")
    with pytest.raises(ValueError):
        infer_schema(str(p))


def test_duplicate_header_raises(tmp_path):
    p = csv_file(tmp_path, "a,b,a", "1,2,3")
    with pytest.raises(ValueError):
        infer_schema(p)


def test_sample_rows_below_one_raises(tmp_path):
    p = csv_file(tmp_path, "a", "1")
    with pytest.raises(ValueError):
        infer_schema(p, sample_rows=0)
    with pytest.raises(ValueError):
        infer_schema(p, sample_rows=-3)
    assert infer_schema(p, sample_rows=None) == {"a": col("int", 0, 1)}


def test_sample_rows_boundary(tmp_path):
    p = csv_file(tmp_path, "a", "1", "2", "x")
    assert infer_schema(p, sample_rows=2) == {"a": col("int", 0, 2)}
    assert infer_schema(p, sample_rows=3) == {"a": col("str", 0, 3)}
    assert infer_schema(p, sample_rows=1) == {"a": col("int", 0, 1)}
    assert infer_schema(p, sample_rows=50) == {"a": col("str", 0, 3)}


def test_short_rows_count_missing_as_null_and_extra_cells_ignored(tmp_path):
    p = csv_file(tmp_path, "a,b,c", "1,2", "3,4,5,6", "7")
    assert infer_schema(p) == {"a": col("int", 0, 3), "b": col("int", 1, 2), "c": col("int", 2, 1)}


def test_all_null_column_and_custom_null_values(tmp_path):
    p = csv_file(tmp_path, "a,b", "-,", "-,", "-,x")
    assert infer_schema(p) == {"a": col("str", 0, 1), "b": col("str", 2, 1)}
    assert infer_schema(p, null_values=("-",)) == {"a": col("str", 3, 0), "b": col("str", 0, 2)}
    assert infer_schema(p, null_values=("-", "")) == {"a": col("str", 3, 0), "b": col("str", 2, 1)}


def test_bool_versus_int_preference(tmp_path):
    p = csv_file(tmp_path, "a,b,c", "1,TRUE,1", "0,No,true", "1,yes,0")
    assert infer_schema(p) == {"a": col("int", 0, 2), "b": col("bool", 0, 3), "c": col("str", 0, 3)}


def test_float_forms(tmp_path):
    p = csv_file(tmp_path, "a,b,c,d", "1e3,inf,1_000,1.5", ".5,2.0,2,2", "3.,3,3, 4", "-2E-2,4,4,4")
    schema = infer_schema(p)
    assert schema["a"] == col("float", 0, 4)
    assert schema["b"] == col("str", 0, 4)
    assert schema["c"] == col("str", 0, 4)
    assert schema["d"] == col("str", 0, 4)


def test_date_column_and_blank_lines_skipped(tmp_path):
    p = csv_file(tmp_path, "d,e", "2024-01-31,2024-13-01", "", "2023-12-01,2024-01-01", "")
    assert infer_schema(p) == {"d": col("date", 0, 2), "e": col("str", 0, 2)}
    assert infer_schema(p, sample_rows=2) == {"d": col("date", 0, 2), "e": col("str", 0, 2)}


def test_blank_first_line_counts_as_no_header(tmp_path):
    p = tmp_path / "blank.csv"
    p.write_text("\nid\n1\n", encoding="utf-8")
    with pytest.raises(ValueError):
        infer_schema(str(p))
```
