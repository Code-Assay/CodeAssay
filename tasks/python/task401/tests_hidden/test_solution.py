import os

import pytest

from src.solution import dedupe, find_duplicates


def build(tmp_path):
    (tmp_path / "sub").mkdir()
    (tmp_path / "a.txt").write_text("same")
    (tmp_path / "sub" / "b.txt").write_text("same")
    (tmp_path / "c.txt").write_text("other")
    return str(tmp_path)


def test_worked_example(tmp_path):
    root = build(tmp_path)
    assert find_duplicates(root) == [["a.txt", "sub/b.txt"]]
    assert dedupe(root) == 4
    assert (tmp_path / "sub" / "b.txt").read_text() == "same"


def test_missing_root_and_bad_arguments(tmp_path):
    with pytest.raises(FileNotFoundError):
        find_duplicates(str(tmp_path / "nope"))
    with pytest.raises(ValueError):
        find_duplicates(str(tmp_path), min_size=-1)
    with pytest.raises(ValueError):
        find_duplicates(str(tmp_path), min_size=True)
    with pytest.raises(ValueError):
        dedupe(str(tmp_path), action="delete")


def test_min_size_excludes_small_and_empty_files(tmp_path):
    (tmp_path / "e1").write_text("")
    (tmp_path / "e2").write_text("")
    (tmp_path / "s1").write_text("ab")
    (tmp_path / "s2").write_text("ab")
    assert find_duplicates(str(tmp_path)) == [["s1", "s2"]]
    assert find_duplicates(str(tmp_path), min_size=0) == [["e1", "e2"], ["s1", "s2"]]
    assert find_duplicates(str(tmp_path), min_size=3) == []


def test_symlinks_are_skipped_and_hidden_files_included(tmp_path):
    (tmp_path / ".h1").write_text("hidden")
    (tmp_path / ".d").mkdir()
    (tmp_path / ".d" / "h2").write_text("hidden")
    os.symlink(tmp_path / ".h1", tmp_path / "link")
    assert find_duplicates(str(tmp_path)) == [[".d/h2", ".h1"]]


def test_large_identical_files_group_by_full_hash(tmp_path):
    data = bytes(range(256)) * 100
    (tmp_path / "big1").write_bytes(data)
    (tmp_path / "big2").write_bytes(data)
    assert find_duplicates(str(tmp_path)) == [["big1", "big2"]]
    assert dedupe(str(tmp_path)) == len(data)


def test_empty_root(tmp_path):
    assert find_duplicates(str(tmp_path)) == []


def test_groups_are_sorted_by_their_first_path(tmp_path):
    for name, text in (("a", "xx"), ("z", "xx"), ("b", "yy"), ("c", "yy")):
        (tmp_path / name).write_text(text)
    assert find_duplicates(str(tmp_path)) == [["a", "z"], ["b", "c"]]
