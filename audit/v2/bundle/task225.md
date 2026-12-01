# task225: Append-Only Log Store with Compaction

## Description

LogStore(path: str) is a key-value store whose whole state is persisted in one append-only text file at path with one JSON object per line. A set record is {"op": "set", "key": <key>, "value": <value>} and a delete record is {"op": "del", "key": <key>}; keys are strings and values are any JSON-serializable data. On construction the store reads the file if it exists (a missing file means an empty store and is created on the first write) and replays every line in order to rebuild an in-memory index, so the last record for a key wins. A line that is not valid JSON, or whose parsed value is not an object with op equal to 'set' or 'del', or that lacks the key field or (for a set record) the value field, raises ValueError during construction, and the message contains the 1-based line number of the bad line. set(key: str, value) -> None appends a set record and updates the index; the store keeps its own copy of the value as it round-trips through JSON, so changing the caller's object after set does not change what get or compact see, and get returns the JSON form (a tuple comes back as a list); a set never rewrites earlier lines, so setting the same key twice leaves two lines in the file. get(key: str) returns the latest value or None when the key is missing or was deleted. delete(key: str) -> bool appends a del record and returns True when the key was live, and returns False without writing anything when the key was not live. keys() -> list[str] returns the live keys sorted ascending. compact() -> int rewrites the file so that it holds exactly one set record per live key, in sorted key order, and returns the number of records removed, meaning the line count before compaction minus the line count after; it writes the new content to a temporary file in the same directory and then moves it over the original with os.replace, so a crash during compaction leaves either the old file or the new file intact, never a partial file. Example: s = LogStore(p); s.set('a', 1); s.set('a', 2); s.set('b', 3); s.delete('b') returns True; the file now has 4 lines; s.get('a') returns 2; s.get('b') returns None; s.keys() returns ['a']; s.compact() returns 3; the file now holds the single line {"op": "set", "key": "a", "value": 2}; LogStore(p).get('a') returns 2.

## Reference solution (src/solution.py)

```python
import json
import os


class LogStore:
    def __init__(self, path):
        self._path = path
        self._index = {}
        self._lines = 0
        if not os.path.exists(path):
            return
        with open(path, "r", encoding="utf-8") as fh:
            for number, line in enumerate(fh, start=1):
                self._lines += 1
                try:
                    record = json.loads(line)
                except ValueError:
                    raise ValueError(f"corrupt record at line {number}") from None
                if not isinstance(record, dict) or record.get("op") not in ("set", "del"):
                    raise ValueError(f"corrupt record at line {number}")
                if "key" not in record or (record["op"] == "set" and "value" not in record):
                    raise ValueError(f"corrupt record at line {number}")
                if record["op"] == "set":
                    self._index[record["key"]] = record["value"]
                else:
                    self._index.pop(record["key"], None)

    def _append(self, record):
        with open(self._path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(record) + "\n")
        self._lines += 1

    def set(self, key, value):
        # Keep an independent JSON copy so later caller mutation cannot alter the store.
        value = json.loads(json.dumps(value))
        self._append({"op": "set", "key": key, "value": value})
        self._index[key] = value

    def get(self, key):
        return self._index.get(key)

    def delete(self, key):
        if key not in self._index:
            return False
        self._append({"op": "del", "key": key})
        del self._index[key]
        return True

    def keys(self):
        return sorted(self._index)

    def compact(self):
        before = self._lines
        tmp = self._path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            for key in sorted(self._index):
                fh.write(json.dumps({"op": "set", "key": key, "value": self._index[key]}) + "\n")
        os.replace(tmp, self._path)
        self._lines = len(self._index)
        return before - self._lines
```

## Full test suite (tests/test_solution.py)

```python
import json
import os

import pytest

from src.solution import LogStore


def lines_of(path):
    with open(path, encoding="utf-8") as fh:
        return [line for line in fh.read().split("\n") if line]


def test_worked_example(tmp_path):
    p = str(tmp_path / "store.log")
    s = LogStore(p)
    s.set("a", 1)
    s.set("a", 2)
    s.set("b", 3)
    assert s.delete("b") is True
    assert len(lines_of(p)) == 4
    assert s.get("a") == 2
    assert s.get("b") is None
    assert s.keys() == ["a"]
    assert s.compact() == 3
    assert [json.loads(line) for line in lines_of(p)] == [{"op": "set", "key": "a", "value": 2}]
    assert LogStore(p).get("a") == 2


def test_reopen_replays_last_record_per_key(tmp_path):
    p = str(tmp_path / "s.log")
    s = LogStore(p)
    s.set("z", {"k": None})
    s.set("x", "one")
    s.set("y", [1, 2])
    s.set("x", "two")
    s.delete("y")
    assert s.keys() == ["x", "z"]
    again = LogStore(p)
    assert again.get("x") == "two"
    assert again.get("y") is None
    assert again.get("z") == {"k": None}
    assert again.keys() == ["x", "z"]


def test_missing_file_is_empty_store(tmp_path):
    p = str(tmp_path / "new.log")
    s = LogStore(p)
    assert s.keys() == []
    assert s.get("a") is None
    assert not os.path.exists(p)
    s.set("a", 0)
    assert os.path.exists(p)
    assert s.get("a") == 0


def test_delete_returns_false_for_missing_and_writes_nothing(tmp_path):
    p = str(tmp_path / "s.log")
    s = LogStore(p)
    s.set("a", 1)
    assert s.delete("nope") is False
    assert s.delete("a") is True
    assert s.delete("a") is False
    assert len(lines_of(p)) == 2
    assert s.get("a") is None


def test_corrupt_first_line_raises_with_line_number(tmp_path):
    p = tmp_path / "bad.log"
    p.write_text("{not json\n", encoding="utf-8")
    with pytest.raises(ValueError) as info:
        LogStore(str(p))
    assert "1" in str(info.value)


def test_corrupt_third_line_reports_line_three(tmp_path):
    p = tmp_path / "bad.log"
    p.write_text(
        json.dumps({"op": "set", "key": "a", "value": 1}) + "\n"
        + json.dumps({"op": "del", "key": "a"}) + "\n"
        + "garbage\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError) as info:
        LogStore(str(p))
    assert "3" in str(info.value)


def test_compact_empty_store_returns_zero(tmp_path):
    p = str(tmp_path / "s.log")
    s = LogStore(p)
    assert s.compact() == 0
    assert s.keys() == []
    assert lines_of(p) == []


def test_compact_removes_stale_and_deleted_records(tmp_path):
    p = str(tmp_path / "s.log")
    s = LogStore(p)
    for i in range(5):
        s.set("k", i)
    s.set("gone", 1)
    s.delete("gone")
    s.set("b", "bee")
    assert s.compact() == 6
    records = [json.loads(line) for line in lines_of(p)]
    assert records == [
        {"op": "set", "key": "b", "value": "bee"},
        {"op": "set", "key": "k", "value": 4},
    ]
    assert s.get("k") == 4
    assert s.get("gone") is None


def test_unknown_op_line_raises_value_error(tmp_path):
    p = tmp_path / "bad.log"
    p.write_text(json.dumps({"op": "upsert", "key": "a", "value": 1}) + "\n", encoding="utf-8")
    with pytest.raises(ValueError):
        LogStore(str(p))


def test_compact_with_nothing_stale_returns_zero(tmp_path):
    p = str(tmp_path / "s.log")
    s = LogStore(p)
    s.set("a", 1)
    s.set("b", 2)
    assert s.compact() == 0
    assert s.keys() == ["a", "b"]
    assert len(lines_of(p)) == 2


def test_set_appends_one_line_per_call(tmp_path):
    p = str(tmp_path / "s.log")
    s = LogStore(p)
    s.set("a", 1)
    s.set("a", 1)
    s.set("a", 1)
    assert len(lines_of(p)) == 3
    assert json.loads(lines_of(p)[-1]) == {"op": "set", "key": "a", "value": 1}


def test_compact_leaves_no_temp_file_and_store_still_usable(tmp_path):
    p = str(tmp_path / "s.log")
    s = LogStore(p)
    s.set("a", 1)
    s.set("a", 2)
    s.compact()
    assert sorted(os.listdir(tmp_path)) == ["s.log"]
    s.set("c", 3)
    assert len(lines_of(p)) == 2
    assert LogStore(p).keys() == ["a", "c"]


def test_set_keeps_its_own_copy_of_mutable_values(tmp_path):
    p = str(tmp_path / "s.log")
    s = LogStore(p)
    value = {"items": [1, 2]}
    s.set("a", value)
    value["items"].append(3)
    value["extra"] = True
    assert s.get("a") == {"items": [1, 2]}
    assert s.compact() == 0
    assert json.loads(lines_of(p)[0]) == {"op": "set", "key": "a", "value": {"items": [1, 2]}}
    assert LogStore(p).get("a") == {"items": [1, 2]}
    s.set("t", (1, 2))
    assert s.get("t") == [1, 2]


def test_record_missing_key_or_value_raises_with_line_number(tmp_path):
    p = tmp_path / "bad.log"
    p.write_text(json.dumps({"op": "set", "key": "a", "value": 1}) + "\n" + json.dumps({"op": "set", "key": "b"}) + "\n", encoding="utf-8")
    with pytest.raises(ValueError) as info:
        LogStore(str(p))
    assert "2" in str(info.value)
    p.write_text(json.dumps({"op": "del"}) + "\n", encoding="utf-8")
    with pytest.raises(ValueError) as info:
        LogStore(str(p))
    assert "1" in str(info.value)


def test_failed_compaction_leaves_old_file_intact(tmp_path, monkeypatch):
    p = str(tmp_path / "s.log")
    s = LogStore(p)
    s.set("a", 1)
    s.set("a", 2)
    s.set("b", 3)
    before = lines_of(p)

    def boom(src, dst):
        raise OSError("simulated crash during replace")

    monkeypatch.setattr(os, "replace", boom)
    with pytest.raises(OSError):
        s.compact()
    assert lines_of(p) == before
    assert LogStore(p).get("a") == 2
    assert LogStore(p).keys() == ["a", "b"]
```
