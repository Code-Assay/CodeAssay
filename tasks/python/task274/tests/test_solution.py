import json
import os

import pytest

from src.solution import diff_snapshots, load_snapshot, save_snapshot, snapshot


def test_worked_example(tmp_path):
    (tmp_path / "a.txt").write_text("one")
    before = snapshot(str(tmp_path))
    (tmp_path / "b.txt").write_text("new")
    (tmp_path / "a.txt").write_text("changed content")
    after = snapshot(str(tmp_path))
    assert diff_snapshots(before, after) == {"added": ["b.txt"], "removed": [], "modified": ["a.txt"]}


def test_snapshot_records_size_and_nested_paths(tmp_path):
    (tmp_path / "d" / "e").mkdir(parents=True)
    (tmp_path / "d" / "e" / "f.bin").write_bytes(b"12345")
    snap = snapshot(str(tmp_path))
    assert list(snap) == ["d/e/f.bin"]
    assert snap["d/e/f.bin"][0] == 5


def test_missing_root_raises_file_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        snapshot(str(tmp_path / "nope"))
    (tmp_path / "file").write_text("x")
    with pytest.raises(FileNotFoundError):
        snapshot(str(tmp_path / "file"))


def test_git_and_pycache_directories_are_skipped(tmp_path):
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "HEAD").write_text("ref")
    (tmp_path / "pkg" / "__pycache__").mkdir(parents=True)
    (tmp_path / "pkg" / "__pycache__" / "m.pyc").write_bytes(b"\x00")
    (tmp_path / "pkg" / "m.py").write_text("pass")
    assert list(snapshot(str(tmp_path))) == ["pkg/m.py"]


def test_empty_directory_gives_empty_snapshot_and_diff(tmp_path):
    assert snapshot(str(tmp_path)) == {}
    assert diff_snapshots({}, {}) == {"added": [], "removed": [], "modified": []}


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


def test_symlinks_are_ignored_and_not_followed(tmp_path):
    (tmp_path / "real.txt").write_text("r")
    os.symlink(tmp_path / "real.txt", tmp_path / "link.txt")
    outside = tmp_path.parent / (tmp_path.name + "_outside")
    outside.mkdir()
    (outside / "o.txt").write_text("o")
    os.symlink(outside, tmp_path / "linkdir")
    assert list(snapshot(str(tmp_path))) == ["real.txt"]


def test_removed_and_modified_by_mtime_only(tmp_path):
    (tmp_path / "a.txt").write_text("same")
    before = snapshot(str(tmp_path))
    os.utime(tmp_path / "a.txt", ns=(before["a.txt"][1] + 10**9, before["a.txt"][1] + 10**9))
    after = snapshot(str(tmp_path))
    assert diff_snapshots(before, after)["modified"] == ["a.txt"]
    assert diff_snapshots(after, {}) == {"added": [], "removed": ["a.txt"], "modified": []}


def test_save_and_load_round_trip_with_sorted_keys(tmp_path):
    snap = {"z.txt": (1, 2), "a.txt": (3, 4)}
    p = tmp_path / "snap.json"
    save_snapshot(snap, str(p))
    text = p.read_text()
    assert text.index('"a.txt"') < text.index('"z.txt"')
    assert load_snapshot(str(p)) == snap


def test_diff_treats_list_and_tuple_values_alike():
    old = {"a": [1, 2]}
    new = {"a": (1, 2), "b": (0, 0)}
    assert diff_snapshots(old, new) == {"added": ["b"], "removed": [], "modified": []}


def test_diff_lists_are_sorted(tmp_path):
    old = {"b": (1, 1), "a": (1, 1)}
    new = {"c": (1, 1), "b": (2, 1), "a": (1, 2)}
    assert diff_snapshots(old, new) == {"added": ["c"], "removed": [], "modified": ["a", "b"]}
