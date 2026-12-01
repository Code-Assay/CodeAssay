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


def test_missing_root_raises_file_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        snapshot(str(tmp_path / "nope"))
    (tmp_path / "file").write_text("x")
    with pytest.raises(FileNotFoundError):
        snapshot(str(tmp_path / "file"))


def test_empty_directory_gives_empty_snapshot_and_diff(tmp_path):
    assert snapshot(str(tmp_path)) == {}
    assert diff_snapshots({}, {}) == {"added": [], "removed": [], "modified": []}


def test_symlinks_are_ignored_and_not_followed(tmp_path):
    (tmp_path / "real.txt").write_text("r")
    os.symlink(tmp_path / "real.txt", tmp_path / "link.txt")
    outside = tmp_path.parent / (tmp_path.name + "_outside")
    outside.mkdir()
    (outside / "o.txt").write_text("o")
    os.symlink(outside, tmp_path / "linkdir")
    assert list(snapshot(str(tmp_path))) == ["real.txt"]


def test_save_and_load_round_trip_with_sorted_keys(tmp_path):
    snap = {"z.txt": (1, 2), "a.txt": (3, 4)}
    p = tmp_path / "snap.json"
    save_snapshot(snap, str(p))
    text = p.read_text()
    assert text.index('"a.txt"') < text.index('"z.txt"')
    assert load_snapshot(str(p)) == snap


def test_diff_lists_are_sorted(tmp_path):
    old = {"b": (1, 1), "a": (1, 1)}
    new = {"c": (1, 1), "b": (2, 1), "a": (1, 2)}
    assert diff_snapshots(old, new) == {"added": ["c"], "removed": [], "modified": ["a", "b"]}
