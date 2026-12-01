# task404: Incremental CSV Appender with Header Check

## Description

Implement append_rows(path: str, header: list[str], rows: list[list]) -> int and read_rows(path: str) -> list[dict]. header must be a non-empty list of unique non-empty str (ValueError otherwise). Every row must be a list whose length equals len(header); a bad row raises ValueError before anything is written or created. When path does not exist, append_rows creates it and writes the header first; when it exists, the first line is parsed with csv.reader and must equal header, otherwise ValueError is raised and nothing is written. Rows are then written with csv.writer using newline='' and UTF-8 in append mode, each cell converted with str, and the number of rows appended is returned (0 is allowed and still creates the file with its header). When the existing file does not end with a newline, a line terminator is written before the first appended row so that the new row does not join the last existing record. read_rows returns the data rows as dicts keyed by the header in file order, with every value a str, and returns [] for a file that holds only a header; a missing file raises FileNotFoundError. Example: append_rows(p, ['id', 'name'], [[1, 'a'], [2, 'b, c']]) == 2, a second call append_rows(p, ['id', 'name'], [[3, 'd']]) == 1, and read_rows(p) == [{'id': '1', 'name': 'a'}, {'id': '2', 'name': 'b, c'}, {'id': '3', 'name': 'd'}], while append_rows(p, ['id'], [[4]]) raises ValueError.

## Reference solution (src/solution.py)

```python
import csv
import os


def _check_header(header) -> None:
    if not isinstance(header, list) or not header:
        raise ValueError("header must be a non-empty list")
    if any(not isinstance(h, str) or not h for h in header):
        raise ValueError("header entries must be non-empty strings")
    if len(set(header)) != len(header):
        raise ValueError("header entries must be unique")


def append_rows(path: str, header: list, rows: list) -> int:
    _check_header(header)
    for row in rows:
        if not isinstance(row, list) or len(row) != len(header):
            raise ValueError("every row must be a list with one cell per header entry")
    exists = os.path.exists(path)
    if exists:
        with open(path, "r", newline="", encoding="utf-8") as fh:
            first = next(csv.reader(fh), None)
        if first != header:
            raise ValueError(f"header mismatch in {path}")
    needs_terminator = False
    if exists:
        with open(path, "rb") as fh:
            fh.seek(0, os.SEEK_END)
            if fh.tell() > 0:
                fh.seek(-1, os.SEEK_END)
                needs_terminator = fh.read(1) != b"\n"
    with open(path, "a", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        if not exists:
            writer.writerow(header)
        elif needs_terminator and rows:
            fh.write("\r\n")
        for row in rows:
            writer.writerow([str(cell) for cell in row])
    return len(rows)


def read_rows(path: str) -> list:
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    with open(path, "r", newline="", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        header = next(reader, None)
        if header is None:
            return []
        return [dict(zip(header, row)) for row in reader]
```

## Full test suite (tests/test_solution.py)

```python
import os

import pytest

from src.solution import append_rows, read_rows


def test_worked_example(tmp_path):
    p = str(tmp_path / "t.csv")
    assert append_rows(p, ["id", "name"], [[1, "a"], [2, "b, c"]]) == 2
    assert append_rows(p, ["id", "name"], [[3, "d"]]) == 1
    assert read_rows(p) == [{"id": "1", "name": "a"}, {"id": "2", "name": "b, c"}, {"id": "3", "name": "d"}]
    with pytest.raises(ValueError):
        append_rows(p, ["id"], [[4]])
    assert len(read_rows(p)) == 3


def test_creates_file_with_header_even_for_zero_rows(tmp_path):
    p = str(tmp_path / "t.csv")
    assert append_rows(p, ["a", "b"], []) == 0
    with open(p, newline="", encoding="utf-8") as fh:
        assert fh.read() == "a,b\r\n"
    assert read_rows(p) == []


def test_bad_header_raises_and_creates_nothing(tmp_path):
    p = str(tmp_path / "t.csv")
    for header in ([], ["a", "a"], ["a", ""], ["a", 1], "ab", None):
        with pytest.raises(ValueError):
            append_rows(p, header, [])
    assert not os.path.exists(p)


def test_bad_row_raises_before_any_write(tmp_path):
    p = str(tmp_path / "t.csv")
    with pytest.raises(ValueError):
        append_rows(p, ["a", "b"], [[1, 2], [3]])
    assert not os.path.exists(p)
    append_rows(p, ["a", "b"], [[1, 2]])
    with pytest.raises(ValueError):
        append_rows(p, ["a", "b"], [[3, 4], (5, 6)])
    assert read_rows(p) == [{"a": "1", "b": "2"}]


def test_header_mismatch_writes_nothing(tmp_path):
    p = str(tmp_path / "t.csv")
    append_rows(p, ["a", "b"], [[1, 2]])
    with pytest.raises(ValueError):
        append_rows(p, ["b", "a"], [[3, 4]])
    with pytest.raises(ValueError):
        append_rows(p, ["a", "b", "c"], [[3, 4, 5]])
    assert read_rows(p) == [{"a": "1", "b": "2"}]


def test_quoting_round_trips(tmp_path):
    p = str(tmp_path / "t.csv")
    cells = ['he said "hi"', "line1\nline2", "a,b", " padded ", ""]
    append_rows(p, ["v"], [[c] for c in cells])
    assert [r["v"] for r in read_rows(p)] == cells


def test_values_are_strings(tmp_path):
    p = str(tmp_path / "t.csv")
    append_rows(p, ["n", "f", "b", "none"], [[1, 2.5, True, None]])
    assert read_rows(p) == [{"n": "1", "f": "2.5", "b": "True", "none": "None"}]


def test_missing_file_read_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        read_rows(str(tmp_path / "missing.csv"))


def test_empty_existing_file_is_read_as_no_rows(tmp_path):
    p = tmp_path / "t.csv"
    p.write_text("", encoding="utf-8")
    assert read_rows(str(p)) == []


def test_unicode_and_many_rows(tmp_path):
    p = str(tmp_path / "t.csv")
    rows = [[i, f"näme {i}"] for i in range(200)]
    assert append_rows(p, ["id", "name"], rows) == 200
    got = read_rows(p)
    assert len(got) == 200
    assert got[199] == {"id": "199", "name": "näme 199"}


def test_quoted_header_in_existing_file_matches(tmp_path):
    p = tmp_path / "t.csv"
    p.write_text('"a,1",b\r\nx,y\r\n', encoding="utf-8")
    assert append_rows(str(p), ["a,1", "b"], [["q", "r"]]) == 1
    assert read_rows(str(p)) == [{"a,1": "x", "b": "y"}, {"a,1": "q", "b": "r"}]


def test_existing_file_without_final_newline_gets_a_new_row(tmp_path):
    p = tmp_path / "t.csv"
    p.write_text("a\n1", encoding="utf-8")
    assert append_rows(str(p), ["a"], [[2]]) == 1
    assert read_rows(str(p)) == [{"a": "1"}, {"a": "2"}]
```
