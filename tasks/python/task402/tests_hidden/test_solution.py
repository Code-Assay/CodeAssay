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


def test_bad_records_write_nothing(tmp_path):
    p = str(tmp_path / "a.log")
    w = JsonLogWriter(p, max_lines=5, backups=1)
    with pytest.raises(TypeError):
        w.write(["not", "a", "dict"], now=1)
    with pytest.raises(TypeError):
        w.write({"obj": object()}, now=1)
    assert not os.path.exists(p)
    assert w.count() == 0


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


def test_reopen_continues_partial_file(tmp_path):
    p = str(tmp_path / "a.log")
    JsonLogWriter(p, max_lines=3, backups=1).write({}, now=1)
    w = JsonLogWriter(p, max_lines=3, backups=1)
    w.write({}, now=2)
    assert w.count() == 2
    w.write({}, now=3)
    assert w.count() == 0
    assert [r["ts"] for r in lines(p + ".1")] == [1, 2, 3]


def test_invalid_line_raises_with_file_name(tmp_path):
    p = str(tmp_path / "a.log")
    with open(p + ".1", "w", encoding="utf-8") as fh:
        fh.write("{oops\n")
    w = JsonLogWriter(p, max_lines=10, backups=1)
    with pytest.raises(ValueError) as info:
        w.read_all()
    assert p + ".1" in str(info.value)


def test_many_rotations_keep_order(tmp_path):
    p = str(tmp_path / "a.log")
    w = JsonLogWriter(p, max_lines=2, backups=3)
    for t in range(1, 10):
        w.write({}, now=t)
    assert [r["ts"] for r in w.read_all()] == [3, 4, 5, 6, 7, 8, 9]
