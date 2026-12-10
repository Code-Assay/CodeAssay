import json
import os

import pytest

from src.solution import diff_snapshots, load_snapshot, save_snapshot, snapshot


def test_rule01_snapshot_returns_dict_of_tuples_of_two_ints(tmp_path):
    """Rule 1: snapshot(root: str) -> dict[str, tuple[int, int]]"""
    (tmp_path / "notes.md").write_text("hello")
    (tmp_path / "data.bin").write_bytes(b"\x00" * 9)
    snap = snapshot(str(tmp_path))
    assert isinstance(snap, dict)
    assert snap
    for key, value in snap.items():
        assert isinstance(key, str)
        assert isinstance(value, tuple)
        assert len(value) == 2
        assert isinstance(value[0], int)
        assert isinstance(value[1], int)


def test_rule02_save_snapshot_returns_none(tmp_path):
    """Rule 2: save_snapshot(snap: dict, path: str) -> None"""
    assert save_snapshot({"k.txt": (4, 9)}, str(tmp_path / "out.json")) is None
    assert save_snapshot({}, str(tmp_path / "empty.json")) is None


def test_rule03_files_in_nested_directories_are_found(tmp_path):
    """Rule 3: snapshot walks root recursively"""
    (tmp_path / "one" / "two" / "three").mkdir(parents=True)
    (tmp_path / "top.txt").write_text("t")
    (tmp_path / "one" / "mid.txt").write_text("m")
    (tmp_path / "one" / "two" / "three" / "deep.txt").write_text("d")
    assert set(snapshot(str(tmp_path))) == {"top.txt", "one/mid.txt", "one/two/three/deep.txt"}


def test_rule05_git_directory_is_skipped(tmp_path):
    """Rule 5: skips any directory named '.git'"""
    (tmp_path / ".git" / "objects" / "ab").mkdir(parents=True)
    (tmp_path / ".git" / "config").write_text("[core]")
    (tmp_path / ".git" / "objects" / "ab" / "cdef").write_bytes(b"x")
    (tmp_path / "keep.txt").write_text("k")
    assert set(snapshot(str(tmp_path))) == {"keep.txt"}


def test_rule06_pycache_directory_is_skipped(tmp_path):
    """Rule 6: or '__pycache__'"""
    (tmp_path / "__pycache__").mkdir()
    (tmp_path / "__pycache__" / "mod.cpython-312.pyc").write_bytes(b"\x01\x02")
    (tmp_path / "mod.py").write_text("x = 1")
    assert set(snapshot(str(tmp_path))) == {"mod.py"}


def test_rule07_skipped_names_apply_below_the_root(tmp_path):
    """Rule 7: at any depth"""
    (tmp_path / "src" / ".git").mkdir(parents=True)
    (tmp_path / "src" / ".git" / "config").write_text("c")
    (tmp_path / "src" / "lib" / "deep" / "__pycache__").mkdir(parents=True)
    (tmp_path / "src" / "lib" / "deep" / "__pycache__" / "x.pyc").write_bytes(b"\x00")
    (tmp_path / "src" / "lib" / "deep" / "code.py").write_text("pass")
    assert set(snapshot(str(tmp_path))) == {"src/lib/deep/code.py"}


def test_rule10_nested_paths_use_forward_slashes(tmp_path):
    """Rule 10: with '/' separators"""
    (tmp_path / "pkg" / "sub").mkdir(parents=True)
    (tmp_path / "pkg" / "sub" / "mod.py").write_text("pass")
    (tmp_path / "pkg" / "readme").write_text("r")
    assert set(snapshot(str(tmp_path))) == {"pkg/sub/mod.py", "pkg/readme"}


def test_rule11_first_item_is_the_size_in_bytes(tmp_path):
    """Rule 11: to the pair (size_in_bytes [...]) from os.stat"""
    (tmp_path / "empty.dat").write_bytes(b"")
    (tmp_path / "big.dat").write_bytes(b"ab" * 617)
    (tmp_path / "accents.txt").write_bytes("héé".encode("utf-8"))
    snap = snapshot(str(tmp_path))
    assert snap["empty.dat"][0] == 0
    assert snap["big.dat"][0] == 1234
    assert snap["accents.txt"][0] == 5


def test_rule12_second_item_is_mtime_ns_of_os_stat(tmp_path):
    """Rule 12: to the pair ([...] mtime_ns) from os.stat"""
    first = tmp_path / "first.txt"
    second = tmp_path / "second.txt"
    first.write_text("1")
    second.write_text("2")
    os.utime(first, ns=(1_600_000_000_000_000_000, 1_600_000_000_000_000_000))
    os.utime(second, ns=(1_700_000_000_500_000_000, 1_700_000_000_500_000_000))
    snap = snapshot(str(tmp_path))
    assert snap["first.txt"][1] == os.stat(first).st_mtime_ns
    assert snap["second.txt"][1] == os.stat(second).st_mtime_ns


def test_rule17_removed_holds_the_paths_only_in_old():
    """Rule 17: removed only in old"""
    old = {"gone.txt": (3, 30), "stay.txt": (1, 10), "also/gone.txt": (2, 20)}
    new = {"stay.txt": (1, 10)}
    assert sorted(diff_snapshots(old, new)["removed"]) == ["also/gone.txt", "gone.txt"]


def test_rule22_saved_values_are_two_element_lists(tmp_path):
    """Rule 22: each value as a two-element list"""
    p = tmp_path / "state.json"
    save_snapshot({"b/c.txt": (10, 20), "a.txt": (0, 5)}, str(p))
    data = json.loads(p.read_text(encoding="utf-8"))
    assert data == {"a.txt": [0, 5], "b/c.txt": [10, 20]}


def test_rule24_load_raises_value_error_for_invalid_json(tmp_path):
    """Rule 24: raises ValueError when the file is not valid JSON"""
    p = tmp_path / "broken.json"
    for text in ("", "snapshot", '{"a.txt": [1, 2]', "{'a.txt': [1, 2]}"):
        p.write_text(text, encoding="utf-8")
        with pytest.raises(ValueError):
            load_snapshot(str(p))


def test_rule25_load_raises_value_error_for_wrong_shape(tmp_path):
    """Rule 25: raises ValueError when [...] or is not an object whose values are two-element lists of ints"""
    p = tmp_path / "shape.json"
    for bad in (
        [["a.txt", [1, 2]]],
        "a.txt",
        {"a.txt": 5},
        {"a.txt": "12"},
        {"a.txt": [1]},
        {"a.txt": [1, 2, 3, 4]},
        {"a.txt": [1.5, 2]},
        {"a.txt": ["1", "2"]},
        {"a.txt": [1, 2], "b.txt": [3]},
    ):
        p.write_text(json.dumps(bad), encoding="utf-8")
        with pytest.raises(ValueError):
            load_snapshot(str(p))
