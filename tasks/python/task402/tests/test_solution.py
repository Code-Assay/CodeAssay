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
