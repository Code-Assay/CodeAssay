import json
import os

import pytest

from src.solution import diff_snapshots, load_snapshot, save_snapshot, snapshot


def test_snapshot_records_size_and_nested_paths(tmp_path):
    (tmp_path / "d" / "e").mkdir(parents=True)
    (tmp_path / "d" / "e" / "f.bin").write_bytes(b"12345")
    snap = snapshot(str(tmp_path))
    assert list(snap) == ["d/e/f.bin"]
    assert snap["d/e/f.bin"][0] == 5


def test_git_and_pycache_directories_are_skipped(tmp_path):
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "HEAD").write_text("ref")
    (tmp_path / "pkg" / "__pycache__").mkdir(parents=True)
    (tmp_path / "pkg" / "__pycache__" / "m.pyc").write_bytes(b"\x00")
    (tmp_path / "pkg" / "m.py").write_text("pass")
    assert list(snapshot(str(tmp_path))) == ["pkg/m.py"]


def test_load_rejects_bad_json_and_bad_shape(tmp_path):
    p = tmp_path / "s.json"
    p.write_text("{not json")
    with pytest.raises(ValueError):
        load_snapshot(str(p))
    p.write_text(json.dumps([1, 2]))
    with pytest.raises(ValueError):
        load_snapshot(str(p))
    p.write_text(json.dumps({"a.txt": [1, "x"]}))
    with pytest.raises(ValueError):
        load_snapshot(str(p))
    p.write_text(json.dumps({"a.txt": [1, 2, 3]}))
    with pytest.raises(ValueError):
        load_snapshot(str(p))


def test_removed_and_modified_by_mtime_only(tmp_path):
    (tmp_path / "a.txt").write_text("same")
    before = snapshot(str(tmp_path))
    os.utime(tmp_path / "a.txt", ns=(before["a.txt"][1] + 10**9, before["a.txt"][1] + 10**9))
    after = snapshot(str(tmp_path))
    assert diff_snapshots(before, after)["modified"] == ["a.txt"]
    assert diff_snapshots(after, {}) == {"added": [], "removed": ["a.txt"], "modified": []}


def test_diff_treats_list_and_tuple_values_alike():
    old = {"a": [1, 2]}
    new = {"a": (1, 2), "b": (0, 0)}
    assert diff_snapshots(old, new) == {"added": ["b"], "removed": [], "modified": []}
