import json
import os

import pytest

from src.solution import JsonLogWriter


def lines(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh]


def test_invalid_parameters(tmp_path):
    p = str(tmp_path / "a.log")
    for kwargs in ({"max_lines": 0, "backups": 1}, {"max_lines": 2, "backups": -1},
                   {"max_lines": True, "backups": 1}, {"max_lines": 2, "backups": 1.0}):
        with pytest.raises(ValueError):
            JsonLogWriter(p, **kwargs)


def test_line_format_is_sorted_json_with_ts(tmp_path):
    p = str(tmp_path / "a.log")
    w = JsonLogWriter(p, max_lines=5, backups=0)
    record = {"z": 1, "a": [1, 2]}
    w.write(record, now=7)
    assert record == {"z": 1, "a": [1, 2]}
    with open(p, encoding="utf-8") as fh:
        assert fh.read() == '{"a": [1, 2], "ts": 7, "z": 1}\n'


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


def test_read_all_skips_missing_backups(tmp_path):
    p = str(tmp_path / "a.log")
    w = JsonLogWriter(p, max_lines=10, backups=3)
    assert w.read_all() == []
    w.write({"k": "v"}, now=1)
    assert w.read_all() == [{"k": "v", "ts": 1}]


def test_rotation_exactly_at_boundary(tmp_path):
    p = str(tmp_path / "a.log")
    w = JsonLogWriter(p, max_lines=3, backups=1)
    w.write({}, now=1)
    w.write({}, now=2)
    assert w.count() == 2 and not os.path.exists(p + ".1")
    w.write({}, now=3)
    assert w.count() == 0 and os.path.exists(p + ".1")


def test_circular_record_raises_type_error_and_writes_nothing(tmp_path):
    p = str(tmp_path / "a.log")
    w = JsonLogWriter(p, max_lines=5, backups=1)
    record = {"k": 1}
    record["self"] = record
    with pytest.raises(TypeError):
        w.write(record, now=1)
    assert not os.path.exists(p)
    assert w.count() == 0
