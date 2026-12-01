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


def test_missing_file_is_empty_store(tmp_path):
    p = str(tmp_path / "new.log")
    s = LogStore(p)
    assert s.keys() == []
    assert s.get("a") is None
    assert not os.path.exists(p)
    s.set("a", 0)
    assert os.path.exists(p)
    assert s.get("a") == 0


def test_corrupt_first_line_raises_with_line_number(tmp_path):
    p = tmp_path / "bad.log"
    p.write_text("{not json\n", encoding="utf-8")
    with pytest.raises(ValueError) as info:
        LogStore(str(p))
    assert "1" in str(info.value)


def test_compact_empty_store_returns_zero(tmp_path):
    p = str(tmp_path / "s.log")
    s = LogStore(p)
    assert s.compact() == 0
    assert s.keys() == []
    assert lines_of(p) == []


def test_unknown_op_line_raises_value_error(tmp_path):
    p = tmp_path / "bad.log"
    p.write_text(json.dumps({"op": "upsert", "key": "a", "value": 1}) + "\n", encoding="utf-8")
    with pytest.raises(ValueError):
        LogStore(str(p))


def test_set_appends_one_line_per_call(tmp_path):
    p = str(tmp_path / "s.log")
    s = LogStore(p)
    s.set("a", 1)
    s.set("a", 1)
    s.set("a", 1)
    assert len(lines_of(p)) == 3
    assert json.loads(lines_of(p)[-1]) == {"op": "set", "key": "a", "value": 1}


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
