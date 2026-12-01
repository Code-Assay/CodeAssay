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


def test_get_returns_a_copy_that_does_not_leak_into_the_store(tmp_path):
    p = str(tmp_path / "log.jsonl")
    s = LogStore(p)
    s.set("a", {"n": 1})
    s.get("a")["n"] = 99
    assert s.get("a") == {"n": 1}
    s.compact()
    assert LogStore(p).get("a") == {"n": 1}
