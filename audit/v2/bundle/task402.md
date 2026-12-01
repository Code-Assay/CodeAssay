# task402: Structured Log Writer with Rotation by Count

## Description

Implement class JsonLogWriter(path: str, max_lines: int, backups: int). max_lines must be an int >= 1 and backups an int >= 0 (bool excluded; ValueError otherwise). write(record: dict, now: int) -> None appends one line to path holding json.dumps of a copy of the record with an added 'ts' field equal to now, using sort_keys=True and a trailing newline; a non-dict record raises TypeError and a record that json cannot serialize (including one that holds a circular reference) raises TypeError before anything is written. When, after a write, the current file holds max_lines lines it rotates: path.<backups> is removed if present, then path.<k> is renamed to path.<k+1> for k from backups-1 down to 1, path is renamed to path.1, and the next write starts a new file. With backups == 0 the full file is simply deleted at rotation. The line count on construction is taken from the existing file when path already exists, so a writer reopened on a partially filled file continues it. read_all() -> list[dict] returns every record from path.<backups> down to path.1 and then the current file, so the list is oldest first, skipping files that do not exist; a line that is not valid JSON raises ValueError naming the file. count() -> int returns the number of lines currently in path (0 when absent). Example: with max_lines=2 and backups=1, after three writes at now=1,2,3 the file path.1 holds the records with ts 1 and 2, path holds ts 3, and read_all() returns them in the order 1, 2, 3.

## Reference solution (src/solution.py)

```python
import json
import os


class JsonLogWriter:
    def __init__(self, path: str, max_lines: int, backups: int):
        for name, value, low in (("max_lines", max_lines, 1), ("backups", backups, 0)):
            if isinstance(value, bool) or not isinstance(value, int) or value < low:
                raise ValueError(f"{name} must be an int >= {low}")
        self.path = path
        self.max_lines = max_lines
        self.backups = backups
        self._lines = self._count_lines(path)

    @staticmethod
    def _count_lines(path: str) -> int:
        if not os.path.exists(path):
            return 0
        with open(path, "r", encoding="utf-8") as fh:
            return sum(1 for _ in fh)

    def _backup(self, k: int) -> str:
        return f"{self.path}.{k}"

    def _rotate(self) -> None:
        if self.backups == 0:
            os.remove(self.path)
        else:
            last = self._backup(self.backups)
            if os.path.exists(last):
                os.remove(last)
            for k in range(self.backups - 1, 0, -1):
                if os.path.exists(self._backup(k)):
                    os.replace(self._backup(k), self._backup(k + 1))
            os.replace(self.path, self._backup(1))
        self._lines = 0

    def write(self, record: dict, now: int) -> None:
        if not isinstance(record, dict):
            raise TypeError("record must be a dict")
        payload = dict(record)
        payload["ts"] = now
        try:
            line = json.dumps(payload, sort_keys=True)
        except ValueError as exc:
            raise TypeError(f"record cannot be serialized: {exc}") from None
        with open(self.path, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
        self._lines += 1
        if self._lines >= self.max_lines:
            self._rotate()

    def _read_file(self, path: str) -> list:
        records = []
        if not os.path.exists(path):
            return records
        with open(path, "r", encoding="utf-8") as fh:
            for line in fh:
                try:
                    records.append(json.loads(line))
                except ValueError:
                    raise ValueError(f"invalid JSON line in {path}") from None
        return records

    def read_all(self) -> list:
        records = []
        for k in range(self.backups, 0, -1):
            records.extend(self._read_file(self._backup(k)))
        records.extend(self._read_file(self.path))
        return records

    def count(self) -> int:
        return self._count_lines(self.path)
```

## Full test suite (tests/test_solution.py)

```python
import json
import os

import pytest

from src.solution import JsonLogWriter


def lines(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh]


def test_worked_example(tmp_path):
    p = str(tmp_path / "app.log")
    w = JsonLogWriter(p, max_lines=2, backups=1)
    for t in (1, 2, 3):
        w.write({"m": "x"}, now=t)
    assert [r["ts"] for r in lines(p + ".1")] == [1, 2]
    assert [r["ts"] for r in lines(p)] == [3]
    assert [r["ts"] for r in w.read_all()] == [1, 2, 3]
    assert w.count() == 1


def test_invalid_parameters(tmp_path):
    p = str(tmp_path / "a.log")
    for kwargs in ({"max_lines": 0, "backups": 1}, {"max_lines": 2, "backups": -1},
                   {"max_lines": True, "backups": 1}, {"max_lines": 2, "backups": 1.0}):
        with pytest.raises(ValueError):
            JsonLogWriter(p, **kwargs)


def test_bad_records_write_nothing(tmp_path):
    p = str(tmp_path / "a.log")
    w = JsonLogWriter(p, max_lines=5, backups=1)
    with pytest.raises(TypeError):
        w.write(["not", "a", "dict"], now=1)
    with pytest.raises(TypeError):
        w.write({"obj": object()}, now=1)
    assert not os.path.exists(p)
    assert w.count() == 0


def test_line_format_is_sorted_json_with_ts(tmp_path):
    p = str(tmp_path / "a.log")
    w = JsonLogWriter(p, max_lines=5, backups=0)
    record = {"z": 1, "a": [1, 2]}
    w.write(record, now=7)
    assert record == {"z": 1, "a": [1, 2]}
    with open(p, encoding="utf-8") as fh:
        assert fh.read() == '{"a": [1, 2], "ts": 7, "z": 1}\n'


def test_rotation_shifts_backups_and_drops_oldest(tmp_path):
    p = str(tmp_path / "a.log")
    w = JsonLogWriter(p, max_lines=1, backups=2)
    for t in range(1, 5):
        w.write({}, now=t)
    assert not os.path.exists(p)
    assert [r["ts"] for r in lines(p + ".1")] == [4]
    assert [r["ts"] for r in lines(p + ".2")] == [3]
    assert not os.path.exists(p + ".3")
    assert [r["ts"] for r in w.read_all()] == [3, 4]
    assert w.count() == 0


def test_zero_backups_deletes_full_file(tmp_path):
    p = str(tmp_path / "a.log")
    w = JsonLogWriter(p, max_lines=2, backups=0)
    w.write({}, now=1)
    assert w.count() == 1
    w.write({}, now=2)
    assert not os.path.exists(p)
    assert not os.path.exists(p + ".1")
    w.write({}, now=3)
    assert [r["ts"] for r in w.read_all()] == [3]


def test_reopen_continues_partial_file(tmp_path):
    p = str(tmp_path / "a.log")
    JsonLogWriter(p, max_lines=3, backups=1).write({}, now=1)
    w = JsonLogWriter(p, max_lines=3, backups=1)
    w.write({}, now=2)
    assert w.count() == 2
    w.write({}, now=3)
    assert w.count() == 0
    assert [r["ts"] for r in lines(p + ".1")] == [1, 2, 3]


def test_read_all_skips_missing_backups(tmp_path):
    p = str(tmp_path / "a.log")
    w = JsonLogWriter(p, max_lines=10, backups=3)
    assert w.read_all() == []
    w.write({"k": "v"}, now=1)
    assert w.read_all() == [{"k": "v", "ts": 1}]


def test_invalid_line_raises_with_file_name(tmp_path):
    p = str(tmp_path / "a.log")
    with open(p + ".1", "w", encoding="utf-8") as fh:
        fh.write("{oops\n")
    w = JsonLogWriter(p, max_lines=10, backups=1)
    with pytest.raises(ValueError) as info:
        w.read_all()
    assert p + ".1" in str(info.value)


def test_rotation_exactly_at_boundary(tmp_path):
    p = str(tmp_path / "a.log")
    w = JsonLogWriter(p, max_lines=3, backups=1)
    w.write({}, now=1)
    w.write({}, now=2)
    assert w.count() == 2 and not os.path.exists(p + ".1")
    w.write({}, now=3)
    assert w.count() == 0 and os.path.exists(p + ".1")


def test_many_rotations_keep_order(tmp_path):
    p = str(tmp_path / "a.log")
    w = JsonLogWriter(p, max_lines=2, backups=3)
    for t in range(1, 10):
        w.write({}, now=t)
    assert [r["ts"] for r in w.read_all()] == [3, 4, 5, 6, 7, 8, 9]


def test_circular_record_raises_type_error_and_writes_nothing(tmp_path):
    p = str(tmp_path / "a.log")
    w = JsonLogWriter(p, max_lines=5, backups=1)
    record = {"k": 1}
    record["self"] = record
    with pytest.raises(TypeError):
        w.write(record, now=1)
    assert not os.path.exists(p)
    assert w.count() == 0
```
